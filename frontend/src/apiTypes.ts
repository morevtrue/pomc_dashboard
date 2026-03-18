export type ReviewItem = {
  id: string;
  created_at: string;
  text: string;
  author_name: string;
  doctor_name: string | null;
  department: string | null;
};

export type ReviewsListResponse = {
  page: number;
  page_size: number;
  total: number;
  items: ReviewItem[];
};

export type SubmitReviewResponse =
  | { result: "pending"; user_message_key: "review_submitted_pending" }
  | {
      result: "blocked";
      user_message_key: "blocked_insult" | "blocked_sensitive";
    };

export type ValidationErrorResponse = {
  error: "validation_error";
  fields: {
    text: "text_required" | "text_too_short" | "text_too_long";
  };
};

export type RateLimitedResponse = {
  user_message_key: "rate_limited";
};

