import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { api } from "../api/client";
import type { AiStatus, ChatMessage, ComplaintFields, DuplicateHit } from "../types";

interface AiState {
  status: AiStatus | null;
  aiMode: "groq" | "mock";
  chat: ChatMessage[];
  loading: boolean;
  duplicates: DuplicateHit[];
}

const GREETING: ChatMessage = {
  role: "assistant",
  content:
    "Ready to process new complaints. You can paste the raw email from the " +
    "customer, or upload a PDF of the complaint report. I'll extract the data " +
    "and run the initial risk assessment.",
};

const initialState: AiState = {
  status: null,
  aiMode: "mock",
  chat: [GREETING],
  loading: false,
  duplicates: [],
};

export const fetchAiStatus = createAsyncThunk("ai/status", () => api.getAiStatus());

export const sendCopilotMessage = createAsyncThunk(
  "ai/copilot",
  (message: string, { getState }) => {
    const state = getState() as {
      ai: AiState;
      complaint: { fields: ComplaintFields };
    };
    // History excludes the just-added user message (passed separately).
    const history = state.ai.chat.slice(0, -1).map((m) => ({ ...m }));
    return api.copilot(message, state.complaint.fields, history);
  },
);

export const sendCopilotFile = createAsyncThunk(
  "ai/copilotFile",
  (file: File, { getState }) => {
    const state = getState() as { complaint: { fields: ComplaintFields } };
    return api.copilotFile(file, state.complaint.fields);
  },
);

const aiSlice = createSlice({
  name: "ai",
  initialState,
  reducers: {
    pushUserMessage: (state, action: PayloadAction<string>) => {
      state.chat.push({ role: "user", content: action.payload });
    },
    resetAi: (state) => {
      state.chat = [GREETING];
      state.duplicates = [];
      state.loading = false;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchAiStatus.fulfilled, (state, action) => {
        state.status = action.payload;
        state.aiMode = action.payload.ai_mode;
      })
      .addCase(sendCopilotMessage.pending, (state) => {
        state.loading = true;
      })
      .addCase(sendCopilotFile.pending, (state) => {
        state.loading = true;
      })
      .addCase(sendCopilotMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.chat.push({ role: "assistant", content: action.payload.reply });
        state.aiMode = action.payload.ai_mode;
        state.duplicates = action.payload.duplicates;
      })
      .addCase(sendCopilotFile.fulfilled, (state, action) => {
        state.loading = false;
        state.chat.push({ role: "assistant", content: action.payload.reply });
        state.aiMode = action.payload.ai_mode;
        state.duplicates = action.payload.duplicates;
      })
      .addCase(sendCopilotMessage.rejected, (state, action) => {
        state.loading = false;
        state.chat.push({
          role: "assistant",
          content: `Sorry, I hit an error: ${action.error.message ?? "unknown"}`,
        });
      })
      .addCase(sendCopilotFile.rejected, (state, action) => {
        state.loading = false;
        state.chat.push({
          role: "assistant",
          content: `I couldn't read that file: ${action.error.message ?? "unknown"}`,
        });
      });
  },
});

export const { pushUserMessage, resetAi } = aiSlice.actions;
export default aiSlice.reducer;
