Feature: Tier-Gated Future Simulation Generation
  As a user who completed an assessment
  I want parallel future branches generated according to my subscription tier
  So that Free users get standard simulations and Pro users can customize horizon and branch count

  Scenario: Free user receives fixed 3-year horizon with 2 parallel branches
    Given a user on "SUBSCRIPTION_TIER_FREE" with a completed assessment
    When the user calls "SimulationService.GenerateFutures" with horizon_years 3 and parallel_branches 2
    Then 2 distinct FutureBranch records are persisted with 3 YearMilestones each

  Scenario: Free user is rejected when requesting Pro simulation parameters
    Given a user on "SUBSCRIPTION_TIER_FREE" with a completed assessment
    When the user calls "SimulationService.GenerateFutures" with horizon_years 7 and parallel_branches 4
    Then the gRPC status code must be "PERMISSION_DENIED"

  Scenario: Pro user customizes horizon and parallel branches within allowed bounds
    Given a user on "SUBSCRIPTION_TIER_PRO" with a completed assessment
    When the user calls "SimulationService.GenerateFutures" with horizon_years 8 and parallel_branches 4
    Then 4 distinct FutureBranch records are persisted with 8 YearMilestones each
    And each branch has timeline_version equal to 1

  Scenario: Cross-user access to another user's simulation branch is rejected
    Given User A owns FutureBranch "B1"
    When User B calls "SimulationService.GetBranchTimeline" with branch_id "B1"
    Then the gRPC status code must be "PERMISSION_DENIED"

  Scenario: Soft-deleted branch is hidden from active queries without physical deletion
    Given a user owns FutureBranch "B1"
    When the user calls "SimulationService.SoftDeleteBranch" for "B1"
    Then "B1" remains in the database with is_deleted true
    And calling "SimulationService.GetBranchTimeline" for "B1" returns "NOT_FOUND"

  Scenario: User exceeding monthly token quota or rate limit is rejected
    Given a Free user has exhausted their monthly_token_quota
    When the user calls "SimulationService.GenerateFutures"
    Then the gRPC status code must be "RESOURCE_EXHAUSTED"


