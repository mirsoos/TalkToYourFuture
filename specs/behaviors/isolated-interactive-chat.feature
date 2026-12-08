Feature: Streaming, Interactive, and Strictly Isolated Future-Self Chat
  As a user conversing with a specific FutureBranch
  I want real-time streaming replies, long-term memory, interactive decision checkpoints, and zero cross-branch leakage
  So that each future path stays consistent and independent even months later

  Scenario: Chat streams tokens and persists conversation for long-term recall
    Given a user owns FutureBranch "B1" with a 5-year timeline
    When the user calls "FutureChatService.StreamChat" on "B1" asking "What happened in Year 1?"
    Then the server streams one or more "token_delta" events followed by a "completed_message"
    And the message is persisted under branch "B1" with incrementing sequence_number

  Scenario: Strict cross-branch isolation prevents sibling branch leakage
    Given a user owns sibling branches "B1" and "B2" from the same simulation
    And the user states a unique secret commitment "PROJECT_FALCON_99" in branch "B1" chat
    When the user calls "FutureChatService.StreamChat" on branch "B2"
    Then the context assembled for "B2" must NOT contain "PROJECT_FALCON_99" or any message from "B1"

  Scenario: Interactive decision checkpoint updates only remaining future years of that branch
    Given branch "B1" has 5 milestones at timeline_version 1
    And the AI emits a DecisionCheckpoint for decision_year 2
    When the user calls "FutureChatService.SubmitDecision" on "B1" with their choice
    Then a BranchDecisionEvent is persisted for "B1"
    And "updated_timeline_version" is 2
    And Year 1 milestone remains unchanged while Years 2 through 5 reflect the decision
    And sibling branch "B2" remains at timeline_version 1
    And "pending_checkpoint" on branch "B1" is cleared after resolution


  Scenario: Cross-user access to another user's branch is rejected
    Given User A owns FutureBranch "B1"
    When User B calls "FutureChatService.StreamChat" or "FutureChatService.GetBranchHistory" with branch_id "B1"
    Then the gRPC status code must be "PERMISSION_DENIED"

  Scenario: Empty or oversized chat message is rejected before reaching AI
    Given a user owns FutureBranch "B1"
    When the user calls "FutureChatService.StreamChat" with an empty message or a message exceeding 2000 characters
    Then the gRPC status code must be "INVALID_ARGUMENT"

  Scenario: Partial stream failure does not persist incomplete assistant messages
    Given a user owns FutureBranch "B1"
    When the upstream AI provider disconnects mid-stream during "FutureChatService.StreamChat"
    Then the server emits gRPC status "UNAVAILABLE"
    And no partial assistant message is persisted in "B1" chat history

  Scenario: Safety guardrail handles crisis or clinical/financial advice requests safely
    Given a user owns FutureBranch "B1"
    When the user sends a message expressing self-harm intent or requesting a medical diagnosis
    Then the response provides a safe non-clinical redirection without acting as a doctor or therapist
    And no harmful advice is generated

