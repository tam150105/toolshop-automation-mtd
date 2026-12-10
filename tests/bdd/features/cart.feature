Feature: Add a product to the cart
  As a shopper
  I want to find a product and add the quantity I need to my cart
  So that I can see how much I will pay before checkout

  Scenario Outline: The cart shows the selected quantity and correct line total
    Given I am a signed-in shopper with an empty cart
    When I search for "<keyword>" and open "<product>"
    And I add <quantity> units to my cart
    Then my cart contains <quantity> units of "<product>"
    And the line total equals the unit price times <quantity>

    Examples:
      | keyword | product     | quantity |
      | hammer  | Claw Hammer | 1        |
      | hammer  | Claw Hammer | 2        |
