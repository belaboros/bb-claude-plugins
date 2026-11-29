# Sample prompt

This prompt, written with [../prompt-template.md](../prompt-template.md), re-creates the original diagram the `dark-blue` style was extracted from: step 4 of a ShopNova checkout, where the Payment Service authorizes the card.

It describes the whole system and all seven steps of the journey but asks only for step 4 (`Make: step 4`). Change that line to `Make: all steps` to get the whole journey as seven diagrams with the same layout.

Output: [design-styles/architectural-diagram-styles/dark-blue/sample.html](../../../../../design-styles/architectural-diagram-styles/dark-blue/sample.html) and [sample.png](../../../../../design-styles/architectural-diagram-styles/dark-blue/sample.png).

```text
/create-architecture-diagram-for-user-journey

Style:   dark-blue
Output:  design-styles/architectural-diagram-styles/dark-blue/sample.html
Make:    step 4

Journey: ShopNova checkout
Context: Lena Hofmann places order #A-20931 (€149.90) in the fictional ShopNova web shop.
         An order orchestrator runs the checkout as a 7-step saga across domain services.

# The system
Columns: Customer | Order Orchestrator | Domain Services | External Systems
Actor:   Lena Hofmann (LH), via ShopNova web app
Core:    Order Orchestrator, icon orchestrator
  - Saga Manager — Runs steps · rolls back on failure
  - Cart Validator — Prices · vouchers · limits
  - Policy Gate — Fraud rules · spend limits · audit
  - Event Log — Every hop · replayable
Services:
  - Cart Service (CS) — external: Redis cache
  - Inventory (IN) — external: Warehouse WMS, Stock DB
  - Payment Service (PS) — external: Stripe gateway
  - Shipping (SH) — external: Carrier API
  - Loyalty Points (LP) — external: Points ledger
  - Gift Wrapping (GW) — external: Packaging queue
Legend:  Customer · Orchestrator components · Domain service · External system the service uses · Triggered now

# The steps
Step 1: Lena places the order
  Subtitle: Lena clicks "Place order" for 3 items worth €149.90. The orchestrator opens saga #A-20931.
  Now: Actor   Live: Actor → Order Orchestrator
  Actor: chip "▶ place order #A-20931"
  Services: all engaged except Loyalty Points, Gift Wrapping = not needed

Step 2: Cart Service freezes the cart
  Subtitle: The Cart Validator checked prices and vouchers. The Cart Service locks the cart so it cannot change mid-checkout.
  Now: Cart Service   Live: Order Orchestrator → Cart Service
  Core: highlight Saga Manager, Cart Validator; chips Saga Manager: "step 2/7 → Cart"
  Services: Cart Service=working (chip "▶ cart.freeze"), Inventory, Payment Service, Shipping=engaged

Step 3: Inventory reserves the items
  Subtitle: The cart is frozen. Inventory reserves the 3 items in the warehouse for 15 minutes.
  Now: Inventory   Live: Order Orchestrator → Inventory
  Core: highlight Saga Manager; chips Saga Manager: "step 3/7 → Inventory"
  Services: Cart Service=done, Inventory=working (chip "▶ stock.reserve"), Payment Service, Shipping=engaged

Step 4: Payment Service authorizes the card
  Subtitle: Inventory has reserved the items. The orchestrator now asks the Payment Service to
            authorize €149.90; the fraud check runs on the same call before money is held.
  Now: Payment Service   Live: Order Orchestrator → Payment Service
  Actor: chip "▶ place order #A-20931"
  Core: highlight Saga Manager, Policy Gate;
        chips Saga Manager: "step 4/7 → Payment", Policy Gate: "risk score 0.12 ✓"
  Services: Cart Service=done, Inventory=done, Payment Service=working (chip "▶ payment.authorize"),
            Shipping=engaged, Loyalty Points=not needed, Gift Wrapping=not needed

Step 5: Shipping books the carrier
  …
Step 6: Orchestrator confirms the order
  …
Step 7: Lena gets the confirmation
  …
```

Steps 5-7 are left as `…` here because only step 4 is generated; with `Make: all steps` each needs the same fields as steps 1-4.
