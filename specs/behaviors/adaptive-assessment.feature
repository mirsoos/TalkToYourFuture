Feature: Per-Assessment Adaptive Question Engine and Resumability
  As a user with a completed profile
  I want non-redundant adaptive questions tailored to my answers and the ability to resume or restart
  So that my personality vector is accurately measured without repetitive questions

  Scenario: Adaptive engine avoids redundant questions from the same exclusion group
    Given an assessment model with multiple questions sharing exclusion_group "anger_baseline"
    When the user answers the first question in "anger_baseline"
    Then subsequent questions returned by "SubmitAnswer" must NOT belong to "anger_baseline"
    And each returned question must not have been asked previously in the same attempt

  Scenario: Returning to an unfinished assessment prompts Resume or Discard
    Given a user started an assessment attempt and answered 3 questions without finishing
    When the user later calls "AssessmentService.StartOrCheckAssessment" for the same assessment type
    Then the returned status must be "ATTEMPT_STATUS_RESUME_REQUIRED"
    And the existing "attempt_id" must be returned

  Scenario: User chooses to resume an unfinished assessment
    Given an unfinished attempt with 3 answered questions
    When the user calls "AssessmentService.ResumeAssessment"
    Then the status must be "ATTEMPT_STATUS_IN_PROGRESS"
    And "answered_count" must be 3

  Scenario: User chooses to discard and start a fresh assessment
    Given an unfinished attempt with 3 answered questions
    When the user calls "AssessmentService.DiscardAndRestartAssessment"
    Then a new "attempt_id" is created with "answered_count" equal to 0
    And the previous attempt is marked discarded

  Scenario: Duplicate idempotency_key on SubmitAnswer replays the cached state
    Given an in-progress attempt with question "Q1"
    When the user submits an answer for "Q1" twice with the same "idempotency_key"
    Then the second call returns the exact cached AssessmentAttemptState without advancing answered_count

  Scenario: Pool exhaustion before min_questions completes gracefully
    Given an assessment model where all remaining unanswered questions share already-used exclusion groups
    When the user submits an answer and no un-excluded question remains
    Then the attempt transitions to "ATTEMPT_STATUS_AWAITING_CONFIRMATION" with the best available trait_vector and summary_text

  Scenario: User confirms assessment summary and unlocks simulation
    Given an attempt in "ATTEMPT_STATUS_AWAITING_CONFIRMATION"
    When the user calls "AssessmentService.ConfirmAssessmentSummary"
    Then the attempt transitions to "ATTEMPT_STATUS_CONFIRMED"
    And the attempt is eligible for "SimulationService.GenerateFutures"

  Scenario: User rejects summary, provides a short correction note, and answers extra questions
    Given an attempt in "ATTEMPT_STATUS_AWAITING_CONFIRMATION"
    When the user calls "AssessmentService.RejectSummaryAndRefine" with user_correction_note "I am calm under pressure, not anxious"
    Then the attempt transitions to "ATTEMPT_STATUS_REFINING" with refinement_round equal to 1
    And the user_correction_note and rejection history are persisted for the AI simulator
    And the engine serves X extra follow-up questions before returning to "ATTEMPT_STATUS_AWAITING_CONFIRMATION"


