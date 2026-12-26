---
title: Testing Android apps
module: 5
position: 1
minutes: 45
objectives:
  - Write unit tests for ViewModels
  - Test Compose UIs
  - Use fakes and test doubles
skills: [android-data-quality-release]
sources:
  - title: "Android Developers: Fundamentals of testing Android apps"
    url: https://developer.android.com/training/testing/fundamentals
  - title: "Android Developers: Testing your Compose layout"
    url: https://developer.android.com/develop/ui/compose/testing
  - title: "Android Developers: Testing Kotlin coroutines on Android"
    url: https://developer.android.com/kotlin/coroutines/test
---

## Why this matters

Android apps run on thousands of device models, ship updates through store review, and can't be hot-fixed on the server: a bug that reaches users stays until they update. Automated tests catch regressions before release, let you refactor with confidence, and document how the app should behave. The architecture from module 3 (ViewModels and repositories with injected dependencies) exists largely to make this testing cheap.

## The testing pyramid on Android

- **Local unit tests** (`src/test`, run on the JVM in seconds): ViewModels, use cases, repositories with fakes, mappers, formatters. Most of your tests.
- **Instrumented tests** (`src/androidTest`, on a device or emulator): Room DAOs and migrations, Compose UI tests, integration with Android APIs.
- **End-to-end tests**: a few critical journeys (sign in, checkout) with Compose testing or UI Automator, ideally on a device farm (Firebase Test Lab, Gradle Managed Devices).
- **Screenshot tests** (Compose Preview Screenshot Testing, Roborazzi, Paparazzi) catch visual regressions.

## Fakes over mocks

A **fake** is a simple working implementation of an interface (an in-memory repository); a **mock** records and verifies calls. Fakes make tests about behaviour rather than implementation details and are reusable across tests. Mocking libraries (MockK) are useful at boundaries you can't fake easily.

## Unit tests in practice

The example tests a cart's ViewModel logic with JUnit 4 and a fake repository (plain Kotlin so it runs anywhere; Android projects use `runTest` from kotlinx-coroutines-test and a test dispatcher for `viewModelScope`). One implementation of the discount calculation has a bug the tests find:

```kotlin
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.JUnitCore

data class Line(val name: String, val unitCents: Int, val qty: Int)
interface CartRepository { fun lines(): List<Line>; fun couponPercent(code: String): Int? }
class FakeCartRepository(private val lines: List<Line>, private val coupons: Map<String, Int> = emptyMap()) : CartRepository {
    override fun lines() = lines
    override fun couponPercent(code: String) = coupons[code]
}
sealed interface CartState { data class Ready(val totalCents: Int, val message: String? = null) : CartState }

open class CartViewModel(private val repo: CartRepository) {
    var state: CartState = CartState.Ready(subtotal()); private set
    protected fun subtotal() = repo.lines().sumOf { it.unitCents * it.qty }
    open fun discount(subtotal: Int, percent: Int) = subtotal * percent / 100
    fun applyCoupon(code: String) {
        val p = repo.couponPercent(code.trim().uppercase())
        state = if (p == null) CartState.Ready(subtotal(), "Coupon not valid")
                else CartState.Ready(subtotal() - discount(subtotal(), p), "Coupon applied: $p% off")
    }
}
class BuggyCartViewModel(repo: CartRepository) : CartViewModel(repo) {
    override fun discount(subtotal: Int, percent: Int) = subtotal / 100 * percent          // integer division too early
}

var factory: (CartRepository) -> CartViewModel = ::CartViewModel
class CartViewModelTest {
    private val repo = FakeCartRepository(listOf(Line("Tea", 349, 2), Line("Honey", 575, 1)), mapOf("SAVE10" to 10))
    @Test fun totalStartsAtSubtotal() = assertEquals(CartState.Ready(1273), factory(repo).state)
    @Test fun validCouponIsCaseAndSpaceInsensitive() {
        val vm = factory(repo); vm.applyCoupon("  save10 ")
        assertEquals(CartState.Ready(1146, "Coupon applied: 10% off"), vm.state)        // 1273 - 127 (rounded down)
    }
    @Test fun invalidCouponKeepsTotalAndShowsMessage() {
        val vm = factory(repo); vm.applyCoupon("NOPE")
        assertEquals(CartState.Ready(1273, "Coupon not valid"), vm.state)
    }
}
fun main() {
    for ((name, f) in listOf<Pair<String, (CartRepository) -> CartViewModel>>("correct implementation" to ::CartViewModel, "buggy implementation" to ::BuggyCartViewModel)) {
        factory = f
        val r = JUnitCore.runClasses(CartViewModelTest::class.java)
        println("$name: ran ${r.runCount}, failed ${r.failureCount}")
        r.failures.forEach { println("  ${it.description.methodName}: ${it.message}") }
    }
}
```

```text
correct implementation: ran 3, failed 0
buggy implementation: ran 3, failed 1
  validCouponIsCaseAndSpaceInsensitive: expected:<Ready(totalCents=1146, message=Coupon applied: 10% off)> but was:<Ready(totalCents=1153, message=Coupon applied: 10% off)>
```

All three tests pass for the correct implementation. The buggy version divides by 100 before multiplying, losing the cents: the test with the coupon fails with an exact expected and actual value, which pinpoints the problem. Notice the tests use only the public behaviour (state after an action) and a fake repository, so they'd keep working if the ViewModel's internals changed.

## Testing coroutines and Flow

Use `runTest` (virtual time, so `delay(5_000)` takes no real time), set `Dispatchers.Main` to a `StandardTestDispatcher` with a JUnit rule, and inject dispatchers rather than hard-coding `Dispatchers.IO`. The Turbine library makes asserting Flow emissions concise.

## Compose UI tests

```kotlin
@get:Rule val compose = createComposeRule()
@Test fun showsErrorAndRetries() {
    var retried = false
    compose.setContent { OrdersScreen(OrdersUiState.Error("No connection"), onRetry = { retried = true }) }
    compose.onNodeWithText("No connection").assertIsDisplayed()
    compose.onNodeWithText("Retry").performClick()
    assertTrue(retried)
}
```

Tests find nodes through the **semantics tree** (text, content descriptions, test tags), the same tree TalkBack uses, so accessible UIs are also easier to test.

## Common mistakes

- **Only manual testing** before releases.
- **Testing implementation details** with heavy mocking.
- **Hard-coded dispatchers**, making coroutine code untestable.
- **Flaky UI tests** with sleeps instead of synchronisation.
- **No migration tests** for Room.

## Try it

Which tests would you write for a login screen with email validation, a "signing in" state, wrong-password errors and navigation to home on success?

Possible answer: local unit tests for the email validator (valid, invalid, empty, whitespace), and for the ViewModel with a fake auth repository: initial state, invalid email disables submit, submit shows the signing-in state, wrong password produces the error state, success emits a navigation event (with `runTest` and Turbine for flows); a Compose UI test that the error message is shown and the button is disabled while signing in; and one end-to-end test of real sign-in against a test account on a device farm.

## Summary

- Most tests should be fast local unit tests of ViewModels and logic, with fakes; fewer instrumented, UI and end-to-end tests.
- Inject dependencies and dispatchers; use `runTest`, test dispatchers and Turbine for coroutines and flows.
- Compose UI tests use the semantics tree; screenshot tests catch visual regressions.

## Key terms

- **Local unit test:** A test running on the JVM without a device.
- **Instrumented test:** A test running on a device or emulator.
- **Fake:** A lightweight working implementation used in tests.
- **runTest:** A coroutine test builder with virtual time.
- **Semantics tree:** Compose's description of UI used by tests and accessibility services.
