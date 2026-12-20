import hashlib
import hmac
import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from urllib.parse import quote

import httpx

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GatewayPaymentInitResult:
    qr_payload: str | None
    bank_snapshot: dict[str, Any]
    provider_txn_id: str | None = None


class PaymentGatewayAdapter(ABC):
    """Unified payment gateway interface (CR-CP-002)."""

    gateway_code: str
    flag_key: str
    display_name_vi: str
    display_name_en: str
    description_vi: str
    description_en: str
    is_primary: bool = False
    is_automated: bool = False
    priority_rank: int = 99
    cost_tier_vi: str = "Theo hợp đồng"
    cost_tier_en: str = "Contract fee"
    settlement_speed_vi: str = "T+1 đến T+3"
    settlement_speed_en: str = "T+1 to T+3"
    webhook_path: str | None = None
    required_env_keys: tuple[str, ...] = ()

    def missing_env_keys(self, settings: Settings | None = None) -> list[str]:
        cfg = settings or get_settings()
        missing: list[str] = []
        for env_key in self.required_env_keys:
            attr = env_key.lower()
            val = str(getattr(cfg, attr, "") or "").strip()
            if not val:
                missing.append(env_key)
        return missing

    def is_bank_config_ready(self, settings: Settings | None = None) -> bool:
        return len(self.missing_env_keys(settings)) == 0 and bool(self.required_env_keys)

    @abstractmethod
    def create_payment(
        self,
        *,
        order_code: str,
        amount_vnd: int,
        payment_reference: str,
        settings: Settings | None = None,
    ) -> GatewayPaymentInitResult:
        raise NotImplementedError

    @abstractmethod
    def query_status(self, *, provider_txn_id: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def verify_webhook(self, *, payload: dict[str, Any], signature: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def refund(self, *, provider_txn_id: str, amount_vnd: int, reason: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def reconcile(
        self,
        *,
        expected_amount_vnd: int,
        received_amount_vnd: int,
        expected_reference: str,
        received_reference: str,
        beneficiary_matched: bool,
    ) -> tuple[bool, str | None]:
        raise NotImplementedError


class PayOSGatewayAdapter(PaymentGatewayAdapter):
    """Primary Automated VietQR Payment Gateway via payOS (https://my.payos.vn).

    Credentials (`PAYOS_CLIENT_ID`, `PAYOS_API_KEY`, `PAYOS_CHECKSUM_KEY`) are loaded
    strictly from environment secrets. Every webhook is verified via constant-time
    HMAC-SHA256 before any order status or subscription entitlement is mutated.
    """

    gateway_code = "payos"
    flag_key = "payment.gateway.payos"
    display_name_vi = "Chuyển khoản VietQR Tự động (payOS)"
    display_name_en = "Automated VietQR Transfer (payOS)"
    description_vi = (
        "Quét mã VietQR qua cổng payOS — xác nhận giao dịch tự động theo thời gian thực "
        "và kích hoạt gói ngay lập tức không cần duyệt thủ công."
    )
    description_en = (
        "Scan VietQR via payOS — real-time automated bank verification and instant plan "
        "activation with cryptographic webhook verification."
    )
    is_primary = True
    is_automated = True
    priority_rank = 1
    cost_tier_vi = "0 VNĐ phí duy trì · Phí GD cực thấp/Miễn phí"
    cost_tier_en = "0 VND monthly fee · Ultra-low/Free per tx"
    settlement_speed_vi = "Real-time (Về TK ngay lập tức)"
    settlement_speed_en = "Real-time (Instant to bank account)"
    webhook_path = "/api/v1/billing/webhooks/payos"
    required_env_keys = ("PAYOS_CLIENT_ID", "PAYOS_API_KEY", "PAYOS_CHECKSUM_KEY")

    def is_bank_config_ready(self, settings: Settings | None = None) -> bool:
        cfg = settings or get_settings()
        return bool(
            cfg.payos_client_id.strip()
            and cfg.payos_api_key.strip()
            and cfg.payos_checksum_key.strip()
        )

    @staticmethod
    def compute_request_signature(
        *,
        amount: int,
        cancel_url: str,
        description: str,
        order_code: int,
        return_url: str,
        checksum_key: str,
    ) -> str:
        raw = (
            f"amount={amount}&cancelUrl={cancel_url}&description={description}"
            f"&orderCode={order_code}&returnUrl={return_url}"
        )
        return hmac.new(
            checksum_key.encode("utf-8"),
            raw.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    @staticmethod
    def compute_webhook_data_signature(data: dict[str, Any], checksum_key: str) -> str:
        parts: list[str] = []
        for key in sorted(data.keys()):
            val = data[key]
            if val is None or val in ("null", "undefined"):
                str_val = ""
            elif isinstance(val, bool):
                str_val = "true" if val else "false"
            elif isinstance(val, (dict, list)):
                str_val = json.dumps(val, separators=(",", ":"), ensure_ascii=False, sort_keys=True)
            else:
                str_val = str(val)
            parts.append(f"{key}={str_val}")
        raw = "&".join(parts)
        return hmac.new(
            checksum_key.encode("utf-8"),
            raw.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def create_payment(
        self,
        *,
        order_code: str,
        amount_vnd: int,
        payment_reference: str,
        settings: Settings | None = None,
    ) -> GatewayPaymentInitResult:
        cfg = settings or get_settings()
        ready = self.is_bank_config_ready(cfg)
        return GatewayPaymentInitResult(
            qr_payload=None,
            bank_snapshot={
                "bank_name": "payOS Automated VietQR",
                "gateway": "payos",
                "payos_gateway_id": cfg.payos_gateway_id,
                "bank_config_ready": ready,
                "order_code": order_code,
                "payment_reference": payment_reference,
                "amount_vnd": amount_vnd,
            },
        )

    async def create_payment_link_async(
        self,
        *,
        numeric_order_code: int,
        order_code: str,
        amount_vnd: int,
        description: str,
        expires_at: datetime | None = None,
        settings: Settings | None = None,
    ) -> GatewayPaymentInitResult:
        """Create a real payOS v2 payment link returning checkoutUrl + VietQR payload.

        Sets `expiredAt` (Unix timestamp in seconds) so payOS automatically expires the
        remote payment link and QR at the exact same timestamp as the CareerOS order.
        """
        cfg = settings or get_settings()
        if not self.is_bank_config_ready(cfg):
            return GatewayPaymentInitResult(
                qr_payload=None,
                bank_snapshot={
                    "bank_name": "payOS Automated VietQR",
                    "gateway": "payos",
                    "payos_gateway_id": cfg.payos_gateway_id,
                    "payos_order_code": numeric_order_code,
                    "bank_config_ready": False,
                    "order_code": order_code,
                    "payment_reference": description,
                    "amount_vnd": amount_vnd,
                },
            )

        clean_desc = description[:25]
        signature = self.compute_request_signature(
            amount=amount_vnd,
            cancel_url=cfg.payos_cancel_url,
            description=clean_desc,
            order_code=numeric_order_code,
            return_url=cfg.payos_return_url,
            checksum_key=cfg.payos_checksum_key.strip(),
        )
        body: dict[str, Any] = {
            "orderCode": numeric_order_code,
            "amount": amount_vnd,
            "description": clean_desc,
            "cancelUrl": cfg.payos_cancel_url,
            "returnUrl": cfg.payos_return_url,
            "signature": signature,
        }
        if expires_at is not None:
            body["expiredAt"] = int(expires_at.timestamp())
        headers = {
            "x-client-id": cfg.payos_client_id.strip(),
            "x-api-key": cfg.payos_api_key.strip(),
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{cfg.payos_api_base_url.rstrip('/')}/v2/payment-requests",
                json=body,
                headers=headers,
            )
            resp.raise_for_status()
            payload = resp.json()

        data = payload.get("data") or {}
        if str(payload.get("code", "")) != "00" or not data:
            raise RuntimeError(f"payOS create link failed: {payload.get('desc') or payload}")

        qr_raw = data.get("qrCode")
        bin_code = str(data.get("bin") or "")
        acc_no = str(data.get("accountNumber") or "")
        acc_name = str(data.get("accountName") or "")
        qr_img_url: str | None = None
        if bin_code and acc_no:
            qr_img_url = (
                f"https://img.vietqr.io/image/{bin_code}-{acc_no}-compact2.png"
                f"?amount={amount_vnd}&addInfo={quote(clean_desc, safe='')}"
                f"&accountName={quote(acc_name, safe='')}"
            )

        snapshot = {
            "bank_name": "payOS Automated VietQR",
            "bank_bin": bin_code,
            "account_number": acc_no,
            "account_name": acc_name,
            "branch": f"payOS Gateway #{cfg.payos_gateway_id}",
            "bank_config_ready": True,
            "checkout_url": data.get("checkoutUrl"),
            "payment_link_id": data.get("paymentLinkId"),
            "payos_order_code": numeric_order_code,
            "payos_expired_at": int(expires_at.timestamp()) if expires_at else None,
            "qr_raw": qr_raw,
            "order_code": order_code,
            "payment_reference": clean_desc,
            "amount_vnd": amount_vnd,
        }
        return GatewayPaymentInitResult(
            qr_payload=qr_img_url or qr_raw,
            bank_snapshot=snapshot,
            provider_txn_id=str(data.get("paymentLinkId") or numeric_order_code),
        )

    async def get_payment_link_status_async(
        self,
        *,
        order_code_or_id: int | str,
        settings: Settings | None = None,
    ) -> dict[str, Any] | None:
        """Query authoritative payment link status from payOS API v2 over HTTPS."""
        cfg = settings or get_settings()
        if not self.is_bank_config_ready(cfg):
            return None
        headers = {
            "x-client-id": cfg.payos_client_id.strip(),
            "x-api-key": cfg.payos_api_key.strip(),
        }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    f"{cfg.payos_api_base_url.rstrip('/')}/v2/payment-requests/{order_code_or_id}",
                    headers=headers,
                )
                resp.raise_for_status()
                payload = resp.json()
            if str(payload.get("code", "")) != "00" or not isinstance(payload.get("data"), dict):
                return None
            data = payload["data"]
            return {
                "status": str(data.get("status") or "").upper(),
                "amount": int(data.get("amount") or 0),
                "amount_paid": int(data.get("amountPaid") or 0),
                "amount_remaining": int(data.get("amountRemaining") or 0),
            }
        except Exception as exc:
            logger.warning(
                "payOS status query failed for order %s: %s",
                order_code_or_id,
                type(exc).__name__,
            )
            return None

    async def cancel_payment_link_async(
        self,
        *,
        order_code_or_id: int | str,
        reason: str = "Order expired on CareerOS AI",
        settings: Settings | None = None,
    ) -> dict[str, Any]:
        """Cancel a pending payOS v2 payment link so QR & checkout URL cannot hang."""
        cfg = settings or get_settings()
        if not self.is_bank_config_ready(cfg):
            return {"ok": False, "remote_status": "UNCONFIGURED"}
        headers = {
            "x-client-id": cfg.payos_client_id.strip(),
            "x-api-key": cfg.payos_api_key.strip(),
            "Content-Type": "application/json",
        }
        clean_reason = (reason or "Order expired on CareerOS AI").strip()[:200]
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.post(
                    f"{cfg.payos_api_base_url.rstrip('/')}/v2/payment-requests/{order_code_or_id}/cancel",
                    json={"cancellationReason": clean_reason},
                    headers=headers,
                )
                resp.raise_for_status()
                payload = resp.json()
            code = str(payload.get("code", ""))
            data = payload.get("data") if isinstance(payload.get("data"), dict) else {}
            remote_status = str(data.get("status") or "").upper()
            if code == "00" or remote_status in {"CANCELLED", "EXPIRED"}:
                return {"ok": True, "remote_status": remote_status or "CANCELLED"}
            return {"ok": False, "remote_status": remote_status or code}
        except Exception as exc:
            logger.warning(
                "payOS cancel failed for order %s: %s",
                order_code_or_id,
                type(exc).__name__,
            )
            return {"ok": False, "remote_status": "ERROR"}

    def query_status(self, *, provider_txn_id: str) -> str:
        return "pending"

    def verify_webhook(
        self,
        *,
        payload: dict[str, Any],
        signature: str,
        settings: Settings | None = None,
    ) -> bool:
        cfg = settings or get_settings()
        key = cfg.payos_checksum_key.strip()
        data = payload.get("data")
        if not key or not signature or not isinstance(data, dict):
            return False
        expected = self.compute_webhook_data_signature(data, key)
        return hmac.compare_digest(expected.lower(), signature.strip().lower())

    def refund(self, *, provider_txn_id: str, amount_vnd: int, reason: str) -> dict[str, Any]:
        return {
            "gateway": self.gateway_code,
            "mode": "payos_manual_bank_refund",
            "provider_txn_id": provider_txn_id,
            "amount_vnd": amount_vnd,
            "reason": reason,
        }

    def reconcile(
        self,
        *,
        expected_amount_vnd: int,
        received_amount_vnd: int,
        expected_reference: str,
        received_reference: str,
        beneficiary_matched: bool,
    ) -> tuple[bool, str | None]:
        if received_amount_vnd != expected_amount_vnd:
            return (
                False,
                f"Amount mismatch: expected {expected_amount_vnd}, received {received_amount_vnd}",
            )
        return True, None


class SePayGatewayAdapter(PaymentGatewayAdapter):
    """Automated VietQR Backup Gateway via SePay (0 VND monthly fee tier, API Key webhook)."""

    gateway_code = "sepay"
    flag_key = "payment.gateway.sepay"
    display_name_vi = "Chuyển khoản VietQR Tự động (SePay)"
    display_name_en = "Automated VietQR Transfer (SePay)"
    description_vi = (
        "Đọc biến động số dư ngân hàng theo thời gian thực qua SePay Webhook — "
        "0 VNĐ phí duy trì ở gói khởi đầu, tiền về thẳng tài khoản."
    )
    description_en = (
        "Real-time bank balance webhook via SePay — 0 VND starter maintenance fee, "
        "instant direct bank settlement."
    )
    is_primary = False
    is_automated = True
    priority_rank = 2
    cost_tier_vi = "0 VNĐ phí duy trì (gói Basic) · 0% chiết khấu"
    cost_tier_en = "0 VND starter monthly fee · 0% commission"
    settlement_speed_vi = "Real-time (Về TK ngay lập tức)"
    settlement_speed_en = "Real-time (Instant to bank account)"
    webhook_path = "/api/v1/billing/webhooks/sepay"
    required_env_keys = ("SEPAY_API_KEY", "SEPAY_ACCOUNT_NUMBER", "SEPAY_BANK_CODE")

    def create_payment(
        self,
        *,
        order_code: str,
        amount_vnd: int,
        payment_reference: str,
        settings: Settings | None = None,
    ) -> GatewayPaymentInitResult:
        cfg = settings or get_settings()
        ready = self.is_bank_config_ready(cfg)
        qr_url: str | None = None
        if ready:
            qr_url = (
                f"https://qr.sepay.vn/img?acc={quote(cfg.sepay_account_number.strip(), safe='')}"
                f"&bank={quote(cfg.sepay_bank_code.strip(), safe='')}"
                f"&amount={amount_vnd}&des={quote(payment_reference, safe='')}"
            )
        return GatewayPaymentInitResult(
            qr_payload=qr_url,
            bank_snapshot={
                "bank_name": f"SePay Automated VietQR ({cfg.sepay_bank_code.strip() or 'VCB'})",
                "bank_bin": cfg.sepay_bank_code.strip(),
                "account_number": cfg.sepay_account_number.strip(),
                "account_name": cfg.sepay_account_name.strip(),
                "branch": "SePay Automated Webhook",
                "bank_config_ready": ready,
                "order_code": order_code,
                "payment_reference": payment_reference,
                "amount_vnd": amount_vnd,
            },
        )

    def query_status(self, *, provider_txn_id: str) -> str:
        return "pending"

    def verify_webhook(
        self,
        *,
        payload: dict[str, Any],
        signature: str,
        settings: Settings | None = None,
    ) -> bool:
        cfg = settings or get_settings()
        expected = cfg.sepay_api_key.strip()
        if not expected or not signature:
            return False
        token = signature.strip()
        if token.lower().startswith("apikey "):
            token = token[7:].strip()
        return hmac.compare_digest(expected, token)

    def refund(self, *, provider_txn_id: str, amount_vnd: int, reason: str) -> dict[str, Any]:
        return {
            "gateway": self.gateway_code,
            "mode": "sepay_manual_bank_refund",
            "provider_txn_id": provider_txn_id,
            "amount_vnd": amount_vnd,
            "reason": reason,
        }

    def reconcile(
        self,
        *,
        expected_amount_vnd: int,
        received_amount_vnd: int,
        expected_reference: str,
        received_reference: str,
        beneficiary_matched: bool,
    ) -> tuple[bool, str | None]:
        if received_amount_vnd != expected_amount_vnd:
            return (
                False,
                f"Amount mismatch: expected {expected_amount_vnd}, received {received_amount_vnd}",
            )
        return True, None


class VietcombankTransferAdapter(PaymentGatewayAdapter):
    """Optional Manual Fallback Payment Method: Vietcombank Bank Transfer."""

    gateway_code = "vietcombank"
    flag_key = "payment.gateway.vietcombank"
    display_name_vi = "Chuyển khoản Ngân hàng Vietcombank (Thủ công)"
    display_name_en = "Vietcombank Bank Transfer (Manual)"
    description_vi = (
        "Chuyển khoản trực tiếp tới tài khoản Vietcombank của CareerOS kèm mã tham chiếu "
        "duy nhất và mã QR chuẩn VietQR. Gói được kích hoạt sau khi đối soát giao dịch hợp lệ."
    )
    description_en = (
        "Direct bank transfer to CareerOS Vietcombank account with a unique order reference "
        "and VietQR code. Subscription activates after verified bank reconciliation."
    )
    is_primary = False
    is_automated = False
    priority_rank = 3
    cost_tier_vi = "0 VNĐ phí duy trì · 0 VNĐ phí giao dịch"
    cost_tier_en = "0 VND monthly fee · 0 VND transaction fee"
    settlement_speed_vi = "Real-time (Đối soát sao kê thủ công)"
    settlement_speed_en = "Real-time (Manual statement reconciliation)"
    webhook_path = None
    required_env_keys = ("VCB_BANK_BIN", "VCB_ACCOUNT_NUMBER", "VCB_ACCOUNT_NAME")

    def is_bank_config_ready(self, settings: Settings | None = None) -> bool:
        cfg = settings or get_settings()
        return bool(
            cfg.vcb_bank_bin.strip()
            and cfg.vcb_account_number.strip()
            and cfg.vcb_account_name.strip()
        )

    def create_payment(
        self,
        *,
        order_code: str,
        amount_vnd: int,
        payment_reference: str,
        settings: Settings | None = None,
    ) -> GatewayPaymentInitResult:
        cfg = settings or get_settings()
        ready = self.is_bank_config_ready(cfg)
        qr_url: str | None = None
        if ready:
            encoded_ref = quote(payment_reference, safe="")
            encoded_name = quote(cfg.vcb_account_name.strip(), safe="")
            qr_url = (
                f"https://img.vietqr.io/image/"
                f"{cfg.vcb_bank_bin.strip()}-{cfg.vcb_account_number.strip()}-compact2.png"
                f"?amount={amount_vnd}&addInfo={encoded_ref}&accountName={encoded_name}"
            )
        snapshot = {
            "bank_name": "Vietcombank (Ngân hàng TMCP Ngoại thương Việt Nam)",
            "bank_bin": cfg.vcb_bank_bin.strip(),
            "account_number": cfg.vcb_account_number.strip(),
            "account_name": cfg.vcb_account_name.strip(),
            "branch": cfg.vcb_branch.strip(),
            "bank_config_ready": ready,
            "order_code": order_code,
            "payment_reference": payment_reference,
            "amount_vnd": amount_vnd,
        }
        return GatewayPaymentInitResult(qr_payload=qr_url, bank_snapshot=snapshot)

    def query_status(self, *, provider_txn_id: str) -> str:
        return "pending"

    def verify_webhook(self, *, payload: dict[str, Any], signature: str) -> bool:
        return False

    def refund(self, *, provider_txn_id: str, amount_vnd: int, reason: str) -> dict[str, Any]:
        return {
            "gateway": self.gateway_code,
            "mode": "manual_bank_transfer_refund",
            "provider_txn_id": provider_txn_id,
            "amount_vnd": amount_vnd,
            "reason": reason,
        }

    def reconcile(
        self,
        *,
        expected_amount_vnd: int,
        received_amount_vnd: int,
        expected_reference: str,
        received_reference: str,
        beneficiary_matched: bool,
    ) -> tuple[bool, str | None]:
        reasons: list[str] = []
        if received_amount_vnd != expected_amount_vnd:
            reasons.append(
                f"Amount mismatch: expected {expected_amount_vnd} VND, "
                f"received {received_amount_vnd} VND"
            )
        norm_expected = "".join(expected_reference.upper().split())
        norm_received = "".join(received_reference.upper().split())
        if norm_expected not in norm_received:
            reasons.append(
                f"Reference mismatch: expected '{expected_reference}' in '{received_reference}'"
            )
        if not beneficiary_matched:
            reasons.append("Beneficiary account does not match approved Vietcombank account")
        if reasons:
            return False, "; ".join(reasons)
        return True, None


class _DeferredGatewayAdapter(PaymentGatewayAdapter):
    """Base adapter for secondary gateways disabled by default until Production approval."""

    def create_payment(
        self,
        *,
        order_code: str,
        amount_vnd: int,
        payment_reference: str,
        settings: Settings | None = None,
    ) -> GatewayPaymentInitResult:
        return GatewayPaymentInitResult(
            qr_payload=None,
            bank_snapshot={
                "gateway": self.gateway_code,
                "order_code": order_code,
                "payment_reference": payment_reference,
                "amount_vnd": amount_vnd,
            },
        )

    def query_status(self, *, provider_txn_id: str) -> str:
        return "pending"

    def verify_webhook(self, *, payload: dict[str, Any], signature: str) -> bool:
        return False

    def refund(self, *, provider_txn_id: str, amount_vnd: int, reason: str) -> dict[str, Any]:
        return {
            "gateway": self.gateway_code,
            "provider_txn_id": provider_txn_id,
            "amount_vnd": amount_vnd,
            "reason": reason,
        }

    def reconcile(
        self,
        *,
        expected_amount_vnd: int,
        received_amount_vnd: int,
        expected_reference: str,
        received_reference: str,
        beneficiary_matched: bool,
    ) -> tuple[bool, str | None]:
        if received_amount_vnd != expected_amount_vnd:
            return False, "Amount mismatch"
        return True, None


class VNPayAdapter(_DeferredGatewayAdapter):
    gateway_code = "vnpay"
    flag_key = "payment.gateway.vnpay"
    display_name_vi = "Cổng thanh toán VNPay"
    display_name_en = "VNPay Gateway"
    description_vi = "Tạm tắt theo cấu hình CR-CP-002 cho đến khi hoàn tất nghiệm thu Production."
    description_en = "Disabled by default under CR-CP-002 pending production approval."


class MoMoAdapter(_DeferredGatewayAdapter):
    gateway_code = "momo"
    flag_key = "payment.gateway.momo"
    display_name_vi = "Ví điện tử MoMo"
    display_name_en = "MoMo Wallet"
    description_vi = "Tạm tắt theo cấu hình CR-CP-002 cho đến khi hoàn tất nghiệm thu Production."
    description_en = "Disabled by default under CR-CP-002 pending production approval."


class ZaloPayAdapter(_DeferredGatewayAdapter):
    gateway_code = "zalopay"
    flag_key = "payment.gateway.zalopay"
    display_name_vi = "Ví điện tử ZaloPay"
    display_name_en = "ZaloPay Wallet"
    description_vi = "Đang chờ ký hợp đồng merchant & kiểm thử sandbox."
    description_en = "Pending merchant onboarding and sandbox verification."


class ViettelMoneyAdapter(_DeferredGatewayAdapter):
    gateway_code = "viettel_money"
    flag_key = "payment.gateway.viettel_money"
    display_name_vi = "Viettel Money"
    display_name_en = "Viettel Money"
    description_vi = "Đang chờ ký hợp đồng merchant & kiểm thử sandbox."
    description_en = "Pending merchant onboarding and sandbox verification."


GATEWAY_ADAPTERS: dict[str, PaymentGatewayAdapter] = {
    "payos": PayOSGatewayAdapter(),
    "sepay": SePayGatewayAdapter(),
    "vietcombank": VietcombankTransferAdapter(),
    "vnpay": VNPayAdapter(),
    "momo": MoMoAdapter(),
    "zalopay": ZaloPayAdapter(),
    "viettel_money": ViettelMoneyAdapter(),
}


def get_gateway_adapter(gateway_code: str) -> PaymentGatewayAdapter | None:
    return GATEWAY_ADAPTERS.get(gateway_code.strip().lower())
