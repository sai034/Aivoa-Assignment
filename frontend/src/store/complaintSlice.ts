import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";
import { api } from "../api/client";
import { EMPTY_FIELDS, type Complaint, type ComplaintFields, type Vocabulary } from "../types";
import { resetAi, sendCopilotFile, sendCopilotMessage } from "./aiSlice";
import type { CopilotResponse } from "../types";

interface ComplaintState {
  fields: ComplaintFields;
  changedKeys: string[];
  status: string;
  vocabulary: Vocabulary | null;
  saved: Complaint[];
  commitStatus: "idle" | "saving" | "success" | "error";
  commitError: string | null;
  lastSaved: Complaint | null;
}

const initialState: ComplaintState = {
  fields: { ...EMPTY_FIELDS },
  changedKeys: [],
  status: "Pending Triage",
  vocabulary: null,
  saved: [],
  commitStatus: "idle",
  commitError: null,
  lastSaved: null,
};

export const fetchVocabulary = createAsyncThunk("complaint/vocab", () =>
  api.getVocabulary(),
);

export const fetchComplaints = createAsyncThunk("complaint/list", () =>
  api.listComplaints(),
);

export const commitComplaint = createAsyncThunk(
  "complaint/commit",
  async (_: void, { getState }) => {
    const state = getState() as { complaint: ComplaintState };
    return api.createComplaint({
      ...state.complaint.fields,
      status: "Committed",
    });
  },
);

const applyCopilot = (state: ComplaintState, payload: CopilotResponse) => {
  if (payload.intent === "question") return;
  // Merge only the fields the copilot returned as populated/changed.
  (Object.keys(payload.fields) as (keyof ComplaintFields)[]).forEach((key) => {
    const value = payload.fields[key];
    if (value !== null && value !== undefined && `${value}`.trim() !== "") {
      state.fields[key] = value;
    }
  });
  state.changedKeys = payload.changed_fields;
  state.status = payload.status || state.status;
};

const complaintSlice = createSlice({
  name: "complaint",
  initialState,
  reducers: {
    setField: (
      state,
      action: PayloadAction<{ key: keyof ComplaintFields; value: string }>,
    ) => {
      state.fields[action.payload.key] = action.payload.value || null;
      state.changedKeys = state.changedKeys.filter((k) => k !== action.payload.key);
    },
    resetForm: (state) => {
      state.fields = { ...EMPTY_FIELDS };
      state.changedKeys = [];
      state.status = "Pending Triage";
      state.commitStatus = "idle";
      state.commitError = null;
    },
    dismissCommitToast: (state) => {
      state.commitStatus = "idle";
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchVocabulary.fulfilled, (state, action) => {
        state.vocabulary = action.payload;
      })
      .addCase(fetchComplaints.fulfilled, (state, action) => {
        state.saved = action.payload;
      })
      .addCase(sendCopilotMessage.fulfilled, (state, action) => {
        applyCopilot(state, action.payload);
      })
      .addCase(sendCopilotFile.fulfilled, (state, action) => {
        applyCopilot(state, action.payload);
      })
      .addCase(resetAi, (state) => {
        state.fields = { ...EMPTY_FIELDS };
        state.changedKeys = [];
        state.status = "Pending Triage";
      })
      .addCase(commitComplaint.pending, (state) => {
        state.commitStatus = "saving";
        state.commitError = null;
      })
      .addCase(commitComplaint.fulfilled, (state, action) => {
        state.commitStatus = "success";
        state.status = "Committed";
        state.lastSaved = action.payload;
        state.saved.unshift(action.payload);
      })
      .addCase(commitComplaint.rejected, (state, action) => {
        state.commitStatus = "error";
        state.commitError = action.error.message ?? "Failed to commit complaint";
      });
  },
});

export const { setField, resetForm, dismissCommitToast } = complaintSlice.actions;
export default complaintSlice.reducer;
