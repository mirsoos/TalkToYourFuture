Feature: Authenticated Onboarding and Mandatory Profile Completion
  As a new or returning user
  I must authenticate via Email or Sign in with Apple and complete my profile
  So that no anonymous guest can access assessments or simulations

  Scenario: Unauthenticated user cannot access assessments or simulations
    Given an unauthenticated client
    When the client calls "AssessmentService.ListTopics"
    Then the gRPC status code must be "UNAUTHENTICATED"

  Scenario: New user registers with email and must complete profile before starting
    Given a user registers with email "ali@example.com" and a valid password
    Then "profile_completed" in the AuthResponse must be false
    When the user calls "AssessmentService.StartOrCheckAssessment" before completing their profile
    Then the gRPC status code must be "FAILED_PRECONDITION"
    And the error message must indicate profile completion is required

  Scenario: User logs in with Sign in with Apple and completes profile
    Given a valid Apple identity token for a new user
    When the user calls "AuthService.LoginWithApple"
    Then a valid access token and refresh token are returned
    When the user calls "AuthService.CompleteProfile" with display_name "Ali", age 30, and life context
    Then "profile_completed" must be true

  Scenario: Soft-deleted user account cannot authenticate or access data
    Given an authenticated user calls "AuthService.SoftDeleteAccount"
    Then the user record is marked soft-deleted in the database without physical deletion
    When the user attempts to call "AuthService.GetProfile" or "AuthService.RefreshToken"
    Then the gRPC status code must be "UNAUTHENTICATED"

