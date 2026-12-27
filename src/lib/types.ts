export type ProjectStatus = "created" | "requirements_pending" | "requirements_review" | "approved" | "in_progress" | "completed" | "failed";
export interface Project { id: string; name: string; description: string; status: ProjectStatus | string; target_stack?: Record<string, string>; created_at: string; }
export type RequirementType = "functional" | "nonfunctional" | "constraint";
export type Priority = "low" | "medium" | "high" | "critical";
export interface Requirement { requirement_key: string; type: RequirementType; description: string; priority: Priority; status: string; acceptance_criteria: string[]; }
export interface ExtractionResult { project_id: string; requirements: Requirement[]; assumptions: string[]; clarification_questions: string[]; }
export interface HealthState { service?: string; status?: string; database?: string; ollama?: string; models?: string[]; }
