# Extensibility API components

Source: Oracle Help Center, "Extensibility API Components" and "Instantiating API Components".
Get a component in `mountToApp(container)` and always check for `null`:

```javascript
var pdp = container.getComponent('PDP');
if (pdp) { /* safe to use */ }
```

The entry point loads in Shopping, MyAccount and Checkout, so a component can be `null` on some pages.
For PDP, PLP and Checkout, some methods only work after the main view has rendered (after the
`afterShowContent` event). The backend component is reached with `Application.getComponent('Cart')`
(only `BackEndCartComponent` exists), and the Backend Extensibility API is deprecated since 2020.1.

| Component | ID for getComponent | Available since (as listed by Oracle) |
|---|---|---|
| Cart | `Cart` | not stated |
| Checkout | `Checkout` | not stated |
| CMS | `CMS` | not stated |
| Environment | `Environment` | not stated |
| Layout | `Layout` | SuiteCommerce 2018.2 |
| LoginRegisterPage | `LoginRegisterPage` | 2019.1 |
| MyAccountMenu | `MyAccountMenu` | 2019.1 |
| PageType | `PageType` | 2019.1 |
| PDP | `PDP` | not stated |
| PLP | `PLP` | not stated |
| Search | `Search` | 2021.1 |
| UserProfile | `UserProfile` | 2019.1 |
| SCISLayout and SCIS Cart | `SCISLayout`, `Cart` | SuiteCommerce InStore only |

Base classes that are not fetched with `getComponent` (add them as AMD dependencies instead):
`SCModel` (2020.1), `SCCollection` (2020.1), `SCView` (2020.2), `SCFormView` (2020.2), `SCCollectionView` (2020.2).
Before 2020.2 extend `Backbone.View`; before 2020.1 extend `Backbone.Model`.

## Methods verified in Oracle docs
- Layout: `addChildView`, `addChildViews`, `addToViewContextDefinition`, `addToViewEventsDefinition`,
  `closeMessage`, `registerView`, `removeChildView`, `removeToViewContextDefinition`,
  `removeToViewEventsDefinition`, `setChildViewIndex`, `showContent`, `showMessage`. Cart and PDP
  extend Layout's methods except `showContent`.
- Adding a child view (short form): `component.addChildView('<placeholder id>', function () { return new MyView(); })`.
- Adding a child view (long form): `component.addChildViews(<main view id>, { '<placeholder id>': { '<new view id>': { childViewIndex: <n>, childViewConstructor: function () { return new MyView(); } } } })`.
  An index below 10 places the view before the placeholder, above 10 after it.
- Main view ids are constants on the component instance, not bare strings: pass `pdp.PDP_FULL_VIEW` (view name `ProductDetails.Full.View`) or `cart.CART_MINI_VIEW`, never `'PDP_FULL_VIEW'`. Constants: PDP `PDP_FULL_VIEW` (default) and `PDP_QUICK_VIEW`; PLP `PLP_VIEW`; Cart `CART_VIEW`
  (default) and `CART_MINI_VIEW`; Checkout `WIZARD_VIEW`. CMS areas use a `cms:` prefix on the placeholder id.
- UserProfile: `getUserProfile()` returns a promise with read-only visitor data.

Method names for PDP, Cart and Environment beyond the above were not verifiable from the pages used.
Read the Extensibility API reference for the user's release before calling them.
