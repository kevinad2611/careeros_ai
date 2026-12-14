from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

from app.core.config import Settings, get_settings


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

    def is_bank_config_ready(self, settings: Settings | None = None) -> bool:
        return False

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


class VietcombankTransferAdapter(PaymentGatewayAdapter):
    """P0 Primary Payment Method: Vietcombank Bank Transfer (secret-driven, never hardcoded)."""

    gateway_code = "vietcombank"
    flag_key = "payment.gateway.vietcombank"
    display_name_vi = "Chuyển khoản Ngân hàng Vietcombank"
    display_name_en = "Vietcombank Bank Transfer"
    description_vi = (
        "Chuyển khoản trực tiếp tới tài khoản Vietcombank của CareerOS kèm mã tham chiếu "
        "duy nhất và mã QR chuẩn VietQR. Gói được kích hoạt sau khi đối soát giao dịch hợp lệ."
    )
    description_en = (
        "Direct bank transfer to CareerOS Vietcombank account with a unique order reference "
        "and VietQR code. Subscription activates after verified bank reconciliation."
    )
    is_primary = True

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
    "vietcombank": VietcombankTransferAdapter(),
    "vnpay": VNPayAdapter(),
    "momo": MoMoAdapter(),
    "zalopay": ZaloPayAdapter(),
    "viettel_money": ViettelMoneyAdapter(),
}


def get_gateway_adapter(gateway_code: str) -> PaymentGatewayAdapter | None:
    return GATEWAY_ADAPTERS.get(gateway_code.strip().lower())
