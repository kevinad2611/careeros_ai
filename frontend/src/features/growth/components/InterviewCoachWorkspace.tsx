"use client";

import {
  CheckCircle2,
  Crown,
  Loader2,
  Lock,
  Mic,
  MicOff,
  Send,
  Sparkles,
  Volume2,
} from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { OutputLanguageSelector } from "@/components/shared/OutputLanguageSelector";
import { QuotaBanner } from "@/components/shared/QuotaBanner";
import {
  UpgradePaywallModal,
  type RequiredUpgradeTier,
} from "@/components/shared/UpgradePaywallModal";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useCareerContextQuery } from "@/features/career-context/hooks";
import { useUserProfileQuery } from "@/features/profile/hooks/use-profile";
import { useSubscriptionStatusQuery } from "@/features/subscription/hooks/use-subscription";
import { ApiClientError } from "@/lib/api-client";
import { useI18n, type Locale } from "@/lib/i18n";
import {
  useCompleteInterviewMutation,
  useCreateInterviewMutation,
  useInterviewSessionDetailQuery,
  useInterviewSessionsQuery,
  useSubmitAnswerMutation,
} from "../hooks";
import type { InterviewDifficulty, InterviewType } from "../schemas";

interface SpeechRecognitionAlternativeLike {
  transcript: string;
}
interface SpeechRecognitionResultLike {
  0: SpeechRecognitionAlternativeLike;
}
interface SpeechRecognitionEventLike {
  results: ArrayLike<SpeechRecognitionResultLike>;
}
interface SpeechRecognitionLike {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((ev: SpeechRecognitionEventLike) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

export function InterviewCoachWorkspace() {
  const { locale, isVi } = useI18n();
  const profileQuery = useUserProfileQuery();
  const careerCtxQuery = useCareerContextQuery();
  const subQuery = useSubscriptionStatusQuery();
  const sessionsQuery = useInterviewSessionsQuery();
  const createMutation = useCreateInterviewMutation();
  const submitMutation = useSubmitAnswerMutation();
  const completeMutation = useCompleteInterviewMutation();

  const [targetRole, setTargetRole] = useState("");
  const [interviewType, setInterviewType] = useState<InterviewType>("technical");
  const [difficulty, setDifficulty] = useState<InterviewDifficulty>("mid");
  const [outputLanguage, setOutputLanguage] = useState<Locale>(locale);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [draftAnswers, setDraftAnswers] = useState<Record<string, string>>({});
  const [recordingQId, setRecordingQId] = useState<string | null>(null);
  const [paywallOpen, setPaywallOpen] = useState(false);
  const [paywallReason, setPaywallReason] = useState<string | undefined>(undefined);
  const [paywallTier, setPaywallTier] = useState<RequiredUpgradeTier>("any");
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);

  const canLeadershipVoice =
    subQuery.data?.entitlements?.leadership_voice_interview ?? false;
  const selectedRequiresPro =
    interviewType === "leadership" || interviewType === "voice" || difficulty === "manager";

  useEffect(() => {
    setOutputLanguage(locale);
  }, [locale]);

  useEffect(() => {
    if (!targetRole && profileQuery.data?.target_role) {
      setTargetRole(profileQuery.data.target_role);
    }
  }, [profileQuery.data, targetRole]);

  useEffect(() => {
    const inferred = careerCtxQuery.data?.inferred_interview_level;
    if (
      inferred === "junior" ||
      inferred === "mid" ||
      inferred === "senior" ||
      inferred === "manager"
    ) {
      setDifficulty(inferred);
    }
  }, [careerCtxQuery.data?.inferred_interview_level]);

  useEffect(() => {
    const first = sessionsQuery.data?.[0];
    if (!activeSessionId && first) {
      setActiveSessionId(first.session_id);
    }
  }, [activeSessionId, sessionsQuery.data]);

  const detailQuery = useInterviewSessionDetailQuery(activeSessionId);
  const activeSession = detailQuery.data ?? null;

  async function handleStartSession(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!targetRole.trim()) return;
    if (selectedRequiresPro && !canLeadershipVoice) {
      setPaywallTier("professional");
      setPaywallReason(
        isVi
          ? "Phỏng vấn Lãnh đạo (Leadership), Giọng nói (Voice) và cấp bậc Manager/Director là quyền lợi riêng của Gói Professional (299.000 VNĐ/30 ngày)."
          : "Leadership, Voice mock interviews, and Manager/Director difficulty require the Professional plan (299,000 VND/30d).",
      );
      setPaywallOpen(true);
      return;
    }
    try {
      const created = await createMutation.mutateAsync({
        target_role: targetRole.trim(),
        interview_type: interviewType,
        difficulty,
        question_count: 5,
        language: outputLanguage,
      });
      setActiveSessionId(created.session_id);
      setDraftAnswers({});
    } catch (error) {
      if (error instanceof ApiClientError && error.status === 402) {
        setPaywallTier(
          error.code === "FEATURE_REQUIRES_PROFESSIONAL" ? "professional" : "any",
        );
        setPaywallReason(error.message);
        setPaywallOpen(true);
      }
    }
  }

  function toggleVoiceInput(questionId: string) {
    if (!canLeadershipVoice) {
      setPaywallTier("professional");
      setPaywallReason(
        isVi
          ? "Ghi âm trả lời phỏng vấn bằng giọng nói (Voice Input) là tính năng của Gói Professional (299.000 VNĐ/30 ngày)."
          : "Voice dictation & Voice Mock Interviews require the Professional plan (299,000 VND/30d).",
      );
      setPaywallOpen(true);
      return;
    }
    if (recordingQId === questionId) {
      recognitionRef.current?.stop();
      setRecordingQId(null);
      return;
    }
    const win = window as unknown as {
      SpeechRecognition?: new () => SpeechRecognitionLike;
      webkitSpeechRecognition?: new () => SpeechRecognitionLike;
    };
    const SpeechRec = win.SpeechRecognition ?? win.webkitSpeechRecognition;
    if (!SpeechRec) return;

    const rec = new SpeechRec();
    rec.lang = activeSession?.language === "en" ? "en-US" : "vi-VN";
    rec.continuous = true;
    rec.interimResults = false;
    rec.onresult = (ev: SpeechRecognitionEventLike) => {
      const parts: string[] = [];
      for (let i = 0; i < ev.results.length; i += 1) {
        const transcript = ev.results[i]?.[0]?.transcript;
        if (transcript) parts.push(transcript);
      }
      setDraftAnswers((prev) => ({
        ...prev,
        [questionId]: `${prev[questionId] ?? ""} ${parts.join(" ")}`.trim(),
      }));
    };
    rec.onend = () => setRecordingQId(null);
    recognitionRef.current = rec;
    setRecordingQId(questionId);
    rec.start();
  }

  function speakQuestion(text: string, lang: Locale) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = lang === "en" ? "en-US" : "vi-VN";
    window.speechSynthesis.speak(utter);
  }

  const typeLabelMap: Record<InterviewType, string> = isVi
    ? {
        hr: "Vòng HR",
        technical: "Chuyên môn",
        leadership: "Lãnh đạo",
        voice: "Giọng nói",
      }
    : {
        hr: "HR",
        technical: "Technical",
        leadership: "Leadership",
        voice: "Voice",
      };

  const diffLabelMap: Record<InterviewDifficulty, string> = isVi
    ? {
        junior: "Junior",
        mid: "Trung cấp",
        senior: "Senior",
        manager: "Quản lý / Giám đốc",
      }
    : {
        junior: "Junior",
        mid: "Mid-Level",
        senior: "Senior",
        manager: "Manager / Director",
      };

  const interviewTypes: { id: InterviewType; label: string }[] = [
    { id: "hr", label: isVi ? "Vòng HR / Hành vi (STAR)" : "HR / Behavioral (STAR)" },
    { id: "technical", label: isVi ? "Vòng Chuyên môn (Technical)" : "Technical Deep-Dive" },
    {
      id: "leadership",
      label: `${isVi ? "Vòng Lãnh đạo (Leadership)" : "Leadership & Executive"}${canLeadershipVoice ? "" : " [Professional]"}`,
    },
    {
      id: "voice",
      label: `${isVi ? "Phỏng vấn Giọng nói (Voice)" : "Voice Mock Interview"}${canLeadershipVoice ? "" : " [Professional]"}`,
    },
  ];

  return (
    <div className="space-y-6">
      {subQuery.data ? (
        <QuotaBanner
          plan={subQuery.data.plan}
          remaining={subQuery.data.ai_quota_remaining}
          limit={subQuery.data.ai_quota_limit}
        />
      ) : null}

      <Card>
        <CardHeader>
          <CardTitle className="text-base">
            {isVi ? "Khởi tạo phiên phỏng vấn mô phỏng AI" : "Start AI Mock Interview Session"}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleStartSession} className="space-y-4">
            <div className="grid gap-4 md:grid-cols-3">
              <div className="space-y-1.5">
                <Label htmlFor="iv-role">{isVi ? "Vị trí ứng tuyển" : "Target Role"}</Label>
                <Input
                  id="iv-role"
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  placeholder="IT Manager, Cloud Engineer..."
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="iv-type">{isVi ? "Loại vòng phỏng vấn" : "Interview Round"}</Label>
                <select
                  id="iv-type"
                  value={interviewType}
                  onChange={(e) => setInterviewType(e.target.value as InterviewType)}
                  className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
                >
                  {interviewTypes.map((it) => (
                    <option key={it.id} value={it.id}>
                      {it.label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="iv-diff">{isVi ? "Cấp độ" : "Difficulty"}</Label>
                <select
                  id="iv-diff"
                  value={difficulty}
                  onChange={(e) => setDifficulty(e.target.value as InterviewDifficulty)}
                  className="flex h-10 w-full rounded-md border border-border bg-surface px-3 text-sm"
                >
                  <option value="junior">Junior</option>
                  <option value="mid">{isVi ? "Trung cấp (Mid-Level)" : "Mid-Level"}</option>
                  <option value="senior">Senior</option>
                  <option value="manager">
                    {isVi ? "Quản lý / Giám đốc" : "Manager / Director"}
                    {canLeadershipVoice ? "" : " [Professional]"}
                  </option>
                </select>
              </div>
            </div>

            {selectedRequiresPro && !canLeadershipVoice ? (
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-ai-accent/40 bg-ai-soft/50 px-3.5 py-2.5 text-xs">
                <span className="flex items-center gap-1.5 font-medium text-foreground">
                  <Crown className="h-4 w-4 text-ai-accent" />
                  {isVi
                    ? "Vòng Leadership, Voice và cấp Manager/Director thuộc Gói Professional (299.000 VNĐ/30 ngày). Gói Miễn phí / Săn việc / Premium hỗ trợ vòng HR & Technical."
                    : "Leadership, Voice rounds, and Manager/Director difficulty require Professional (299k VND/30d). HR & Technical rounds are available on all plans."}
                </span>
                <Badge variant="ai">Professional</Badge>
              </div>
            ) : null}

            <div className="flex flex-wrap items-end justify-between gap-4">
              <OutputLanguageSelector
                id="interview-output-lang"
                value={outputLanguage}
                onChange={setOutputLanguage}
                label={isVi ? "Ngôn ngữ phỏng vấn" : "Interview Language"}
                disabled={createMutation.isPending}
              />
              <Button type="submit" disabled={createMutation.isPending || !targetRole.trim()}>
                {createMutation.isPending ? (
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                ) : (
                  <Sparkles className="mr-2 h-4 w-4" />
                )}
                {isVi ? "Bắt đầu phiên (5 câu · 1 lượt AI)" : "Start Session (5 Qs · 1 AI credit)"}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {sessionsQuery.data && sessionsQuery.data.length > 0 ? (
        <div className="flex flex-wrap gap-2">
          {sessionsQuery.data.map((s) => (
            <Button
              key={s.session_id}
              type="button"
              size="sm"
              variant={activeSessionId === s.session_id ? "default" : "outline"}
              onClick={() => setActiveSessionId(s.session_id)}
            >
              {s.target_role} · {typeLabelMap[s.interview_type]}
              {typeof s.overall_score === "number" ? ` (${s.overall_score}/100)` : ""}
            </Button>
          ))}
        </div>
      ) : null}

      {activeSession ? (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-surface p-4">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-bold text-foreground">{activeSession.target_role}</h2>
              <Badge variant="ai">{typeLabelMap[activeSession.interview_type]}</Badge>
              <Badge variant="outline">{diffLabelMap[activeSession.difficulty]}</Badge>
              {typeof activeSession.overall_score === "number" ? (
                <Badge variant="success" className="font-mono">
                  {isVi ? "Điểm tổng" : "Overall"}: {activeSession.overall_score}/100
                </Badge>
              ) : null}
            </div>
            <Button
              type="button"
              variant="outline"
              disabled={
                completeMutation.isPending ||
                !activeSession.questions.some((q) => Boolean(q.answer))
              }
              onClick={() => completeMutation.mutate(activeSession.session_id)}
            >
              {completeMutation.isPending ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <CheckCircle2 className="mr-2 h-4 w-4 text-success" />
              )}
              {isVi ? "Tổng kết & Tạo Kế hoạch cải thiện" : "Complete & Generate Improvement Plan"}
            </Button>
          </div>

          {activeSession.improvement_plan ? (
            <Card className="border-primary/30 bg-primary-soft/40">
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between gap-2">
                  <CardTitle className="text-base">
                    {isVi ? "Kế hoạch Cải thiện Phỏng vấn" : "Interview Improvement Plan"}
                  </CardTitle>
                  <Badge variant="ai">{activeSession.improvement_plan.readiness_verdict}</Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <p className="text-foreground">{activeSession.improvement_plan.summary}</p>
                <div className="grid gap-4 md:grid-cols-3">
                  <div>
                    <p className="mb-1 text-xs font-semibold text-success">
                      {isVi ? "Điểm mạnh nổi bật" : "Top Strengths"}
                    </p>
                    <ul className="list-disc space-y-1 pl-4 text-xs text-foreground">
                      {activeSession.improvement_plan.top_strengths.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="mb-1 text-xs font-semibold text-warning">
                      {isVi ? "Lỗ hổng cần ưu tiên" : "Priority Gaps"}
                    </p>
                    <ul className="list-disc space-y-1 pl-4 text-xs text-foreground">
                      {activeSession.improvement_plan.priority_gaps.map((g) => (
                        <li key={g}>{g}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="mb-1 text-xs font-semibold text-primary">
                      {isVi ? "Bước luyện tập tiếp theo" : "Next Practice Steps"}
                    </p>
                    <ul className="list-disc space-y-1 pl-4 text-xs text-foreground">
                      {activeSession.improvement_plan.next_steps.map((n) => (
                        <li key={n}>{n}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </CardContent>
            </Card>
          ) : null}

          {activeSession.questions.map((q) => {
            const draft = draftAnswers[q.question_id] ?? q.answer?.answer_text ?? "";
            const isRecording = recordingQId === q.question_id;
            return (
              <Card key={q.question_id}>
                <CardHeader className="pb-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex min-w-0 flex-wrap items-center gap-2">
                      <Badge variant="outline" className="font-mono">
                        Q{q.order_index}
                      </Badge>
                      <Badge
                        variant="default"
                        className="max-w-full shrink whitespace-normal break-words text-left leading-snug"
                      >
                        {q.category}
                      </Badge>
                      <span className="text-xs text-text-secondary">{q.expected_competency}</span>
                    </div>
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      onClick={() => speakQuestion(q.question_text, activeSession.language)}
                    >
                      <Volume2 className="mr-1 h-4 w-4" />
                      {isVi ? "Nghe câu hỏi" : "Read Aloud"}
                    </Button>
                  </div>
                  <p className="pt-1 text-sm font-semibold text-foreground">{q.question_text}</p>
                </CardHeader>
                <CardContent className="space-y-3">
                  <Textarea
                    id={`interview-answer-${q.question_id}`}
                    name={`interview-answer-${q.question_id}`}
                    aria-label={`${isVi ? "Câu trả lời cho câu hỏi" : "Answer for question"} ${q.order_index}`}
                    rows={4}
                    value={draft}
                    onChange={(e) =>
                      setDraftAnswers((prev) => ({ ...prev, [q.question_id]: e.target.value }))
                    }
                    placeholder={
                      isVi
                        ? "Nhập câu trả lời theo cấu trúc STAR (hoặc bấm Micro để nói)..."
                        : "Type your STAR answer (or click Mic to dictate)..."
                    }
                  />
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <Button
                      type="button"
                      size="sm"
                      variant={isRecording ? "destructive" : "outline"}
                      onClick={() => toggleVoiceInput(q.question_id)}
                    >
                      {isRecording ? (
                        <MicOff className="mr-1.5 h-4 w-4" />
                      ) : canLeadershipVoice ? (
                        <Mic className="mr-1.5 h-4 w-4" />
                      ) : (
                        <Lock className="mr-1.5 h-3.5 w-3.5 text-ai-accent" />
                      )}
                      {isRecording
                        ? isVi
                          ? "Dừng ghi âm"
                          : "Stop Mic"
                        : isVi
                          ? canLeadershipVoice
                            ? "Trả lời bằng giọng nói"
                            : "Giọng nói (Professional)"
                          : canLeadershipVoice
                            ? "Voice Input"
                            : "Voice Input (Professional)"}
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      disabled={submitMutation.isPending || draft.trim().length < 10}
                      onClick={() =>
                        submitMutation.mutate({
                          sessionId: activeSession.session_id,
                          question_id: q.question_id,
                          answer_text: draft.trim(),
                          input_mode:
                            activeSession.interview_type === "voice" ? "voice" : "text",
                        })
                      }
                    >
                      {submitMutation.isPending ? (
                        <Loader2 className="mr-1.5 h-4 w-4 animate-spin" />
                      ) : (
                        <Send className="mr-1.5 h-4 w-4" />
                      )}
                      {isVi ? "Chấm điểm câu trả lời" : "Evaluate Answer"}
                    </Button>
                  </div>

                  {q.answer ? (
                    <div className="space-y-2.5 rounded-lg border border-border bg-surface-muted/40 p-3.5 text-xs">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-semibold text-foreground">
                          {isVi ? "Đánh giá AI" : "AI Evaluation"}
                        </span>
                        <Badge variant="success" className="font-mono">
                          {q.answer.score}/100
                        </Badge>
                      </div>
                      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                        <div className="rounded bg-surface p-2 text-center">
                          <p className="text-[11px] text-text-muted">Clarity</p>
                          <p className="font-mono font-bold">{q.answer.rubric_scores.clarity}</p>
                        </div>
                        <div className="rounded bg-surface p-2 text-center">
                          <p className="text-[11px] text-text-muted">Technical</p>
                          <p className="font-mono font-bold">
                            {q.answer.rubric_scores.technical_depth}
                          </p>
                        </div>
                        <div className="rounded bg-surface p-2 text-center">
                          <p className="text-[11px] text-text-muted">STAR</p>
                          <p className="font-mono font-bold">
                            {q.answer.rubric_scores.star_structure}
                          </p>
                        </div>
                        <div className="rounded bg-surface p-2 text-center">
                          <p className="text-[11px] text-text-muted">Relevance</p>
                          <p className="font-mono font-bold">{q.answer.rubric_scores.relevance}</p>
                        </div>
                      </div>
                      <div className="grid gap-3 md:grid-cols-2">
                        <div>
                          <p className="font-semibold text-success">
                            {isVi ? "Điểm tốt:" : "Strengths:"}
                          </p>
                          <ul className="list-disc pl-4">
                            {q.answer.strengths.map((s) => (
                              <li key={s}>{s}</li>
                            ))}
                          </ul>
                        </div>
                        <div>
                          <p className="font-semibold text-warning">
                            {isVi ? "Cần cải thiện:" : "Improvements:"}
                          </p>
                          <ul className="list-disc pl-4">
                            {q.answer.improvements.map((im) => (
                              <li key={im}>{im}</li>
                            ))}
                          </ul>
                        </div>
                      </div>
                      <div className="rounded border border-primary/20 bg-primary-soft/40 p-2.5">
                        <p className="font-semibold text-primary">
                          {isVi ? "Gợi ý câu trả lời mẫu:" : "Suggested Ideal Answer:"}
                        </p>
                        <p className="mt-1 whitespace-pre-line text-foreground">
                          {q.answer.ideal_answer}
                        </p>
                      </div>
                    </div>
                  ) : null}
                </CardContent>
              </Card>
            );
          })}
        </div>
      ) : null}

      <UpgradePaywallModal
        open={paywallOpen}
        onClose={() => setPaywallOpen(false)}
        reason={paywallReason}
        requiredTier={paywallTier}
      />
    </div>
  );
}
