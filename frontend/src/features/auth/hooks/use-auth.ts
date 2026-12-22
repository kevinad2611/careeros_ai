"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { ApiClientError } from "@/lib/api-client";
import {
  forgotPasswordRequest,
  loginUser,
  logoutUser,
  registerUser,
  resetPasswordRequest,
  verifyEmailRequest,
} from "../api";
import { clearAuthSession, setAuthSession } from "../session";

function notifyError(error: unknown, fallbackMessage: string): void {
  const message =
    error instanceof ApiClientError ? error.message : fallbackMessage;
  toast.error(message, { duration: 6000 });
}

export function useRegisterMutation() {
  return useMutation({
    mutationFn: registerUser,
    onSuccess: () => {
      toast.success("Đăng ký thành công! Vui lòng kiểm tra email xác thực.");
    },
    onError: (err) => notifyError(err, "Không thể đăng ký tài khoản."),
  });
}

export function useLoginMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: loginUser,
    onSuccess: (data) => {
      queryClient.clear();
      setAuthSession(data.access_token);
      toast.success(`Chào mừng trở lại, ${data.user.full_name}!`);
    },
    onError: (err) => notifyError(err, "Đăng nhập không thành công."),
  });
}

export function useLogoutMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: logoutUser,
    onSettled: () => {
      clearAuthSession();
      queryClient.clear();
    },
    onSuccess: () => {
      toast.success("Đã đăng xuất an toàn.");
    },
  });
}

export function useVerifyEmailMutation() {
  return useMutation({
    mutationFn: verifyEmailRequest,
    onSuccess: (data) => {
      toast.success(data.message);
    },
    onError: (err) => notifyError(err, "Không thể xác thực email."),
  });
}

export function useForgotPasswordMutation() {
  return useMutation({
    mutationFn: forgotPasswordRequest,
    onSuccess: (data) => {
      toast.success(data.message);
    },
    onError: (err) => notifyError(err, "Không thể gửi yêu cầu khôi phục mật khẩu."),
  });
}

export function useResetPasswordMutation() {
  return useMutation({
    mutationFn: resetPasswordRequest,
    onSuccess: (data) => {
      toast.success(data.message);
    },
    onError: (err) => notifyError(err, "Không thể đặt lại mật khẩu."),
  });
}
