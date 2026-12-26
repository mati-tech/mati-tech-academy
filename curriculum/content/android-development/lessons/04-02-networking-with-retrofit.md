---
title: Networking with Retrofit
module: 4
position: 2
minutes: 45
objectives:
  - Call REST APIs
  - Parse JSON with Kotlin serialization
  - Handle errors and retries
skills: [android-app-architecture]
sources:
  - title: "Retrofit documentation"
    url: https://square.github.io/retrofit/
  - title: "Kotlin serialization guide"
    url: https://github.com/Kotlin/kotlinx.serialization/blob/master/docs/serialization-guide.md
  - title: "Android Developers: Connect to the network"
    url: https://developer.android.com/develop/connectivity/network-ops/connecting
---

## Why this matters

Most apps talk to a server: loading products, sending orders, syncing notes. Mobile networks are slow, flaky and expensive: requests time out in lifts, return errors when servers are overloaded, and arrive twice when users tap "Pay" again. Good networking code turns these realities into a calm experience: cached data first, clear errors, sensible retries that don't hammer the server, and no duplicate orders.

## Retrofit and Kotlin serialization

**Retrofit** turns an annotated interface into an HTTP client; **OkHttp** does the actual work (connection pooling, HTTP/2, caching, interceptors); **kotlinx.serialization** (or Moshi) converts JSON.

```kotlin
@Serializable data class ProductDto(val id: Long, val name: String, @SerialName("price_cents") val priceCents: Int)

interface ShopApi {
    @GET("products") suspend fun products(@Query("page") page: Int): List<ProductDto>
    @POST("orders") suspend fun placeOrder(@Header("Idempotency-Key") key: String, @Body order: OrderRequest): OrderDto
}

val json = Json { ignoreUnknownKeys = true }            // tolerate new fields the server adds later
val api = Retrofit.Builder()
    .baseUrl("https://api.example.com/v1/")
    .client(OkHttpClient.Builder().callTimeout(15, TimeUnit.SECONDS).addInterceptor(authInterceptor).build())
    .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
    .build()
    .create(ShopApi::class.java)
```

Keep DTOs (network models) separate from database entities and UI models, mapping between them in the repository, so a server change doesn't ripple through the app.

## Errors and retries

Network calls fail in different ways: no connection, timeouts, HTTP 4xx (your request is wrong: don't retry), HTTP 5xx and 429 (server trouble: retry later, respecting `Retry-After`). Retries should use **exponential backoff with jitter**, and requests that change data should carry an **idempotency key** so a retried "place order" isn't processed twice.

The example runs a real local HTTP server (the JDK's built-in server) that fails twice with 503 before succeeding, and a Kotlin client (the JDK's `HttpClient`, standing in for OkHttp) with backoff, error classification and an idempotency key, then submits the same order twice:

```kotlin
import com.sun.net.httpserver.HttpServer
import java.net.InetSocketAddress
import java.net.URI
import java.net.http.*

fun main() {
    var productCalls = 0
    val processedOrders = mutableMapOf<String, Int>()            // idempotency key -> order number
    val server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0)
    server.createContext("/products") { ex ->
        productCalls++
        val (code, body) = if (productCalls <= 2) 503 to """{"error":"overloaded"}"""
                           else 200 to """[{"id":1,"name":"Kettle","price_cents":2999,"colour":"red"},{"id":2,"name":"Mug","price_cents":899}]"""
        ex.sendResponseHeaders(code, body.length.toLong()); ex.responseBody.use { it.write(body.toByteArray()) }
    }
    server.createContext("/orders") { ex ->
        val key = ex.requestHeaders.getFirst("Idempotency-Key") ?: ""
        val number = processedOrders.getOrPut(key) { processedOrders.size + 1001 }
        val body = """{"order":$number}"""
        ex.sendResponseHeaders(200, body.length.toLong()); ex.responseBody.use { it.write(body.toByteArray()) }
    }
    server.start()
    val base = "http://127.0.0.1:${server.address.port}"
    val client = HttpClient.newHttpClient()
    val random = java.util.Random(7)

    fun <T> withRetry(name: String, maxAttempts: Int = 4, call: () -> HttpResponse<String>, parse: (String) -> T): T? {
        for (attempt in 1..maxAttempts) {
            val r = call()
            when (r.statusCode()) {
                in 200..299 -> { println("$name: attempt $attempt -> ${r.statusCode()}"); return parse(r.body()) }
                in 400..499 -> { println("$name: attempt $attempt -> ${r.statusCode()} (client error, not retried)"); return null }
                else -> {
                    val backoff = (200L shl (attempt - 1)) + random.nextInt(100)    // 200, 400, 800 ms ... plus jitter
                    println("$name: attempt $attempt -> ${r.statusCode()}, retrying in $backoff ms")
                    Thread.sleep(backoff / 10)                                       // (sleep shortened for the demo)
                }
            }
        }
        return null
    }
    val products = withRetry("GET /products", call = {
        client.send(HttpRequest.newBuilder(URI("$base/products")).build(), HttpResponse.BodyHandlers.ofString())
    }) { body -> Regex(""""name":"([^"]+)","price_cents":(\d+)""").findAll(body).map { it.groupValues[1] to it.groupValues[2].toInt() }.toList() }
    println("parsed products (unknown field 'colour' ignored): $products")

    val key = java.util.UUID.nameUUIDFromBytes("cart-42".toByteArray()).toString()
    repeat(2) { i ->
        val order = withRetry("POST /orders (tap ${i + 1})", call = {
            client.send(HttpRequest.newBuilder(URI("$base/orders")).header("Idempotency-Key", key)
                .POST(HttpRequest.BodyPublishers.ofString("""{"cart":42}""")).build(), HttpResponse.BodyHandlers.ofString())
        }) { it }
        println("  server answered $order")
    }
    println("orders actually created on the server: ${processedOrders.size}")
    server.stop(0)
}
```

```text
GET /products: attempt 1 -> 503, retrying in 236 ms
GET /products: attempt 2 -> 503, retrying in 464 ms
GET /products: attempt 3 -> 200
parsed products (unknown field 'colour' ignored): [(Kettle, 2999), (Mug, 899)]
POST /orders (tap 1): attempt 1 -> 200
  server answered {"order":1001}
POST /orders (tap 2): attempt 1 -> 200
  server answered {"order":1001}
orders actually created on the server: 1
```

The client retried the overloaded server with growing delays and succeeded on the third attempt; parsing extracted the fields it needs and ignored an extra field (as `ignoreUnknownKeys` does). Tapping "Pay" twice sent the same idempotency key, so the server returned the same order number and created only one order. In a real app the delays aren't shortened, retries happen in the repository or WorkManager (for sync), and the UI shows cached data while loading.

## Good habits

- **Offline-first**: show data from Room, refresh from the network, write results to Room (lesson 6.1).
- Map exceptions to user-friendly UI states ("You're offline. Showing saved data.").
- Timeouts on every call; cancel with the coroutine scope.
- HTTPS only (cleartext is blocked by default since API 28); never put API secrets in the app (lesson 5.3).
- Paginate large lists (Paging 3 library).

## Common mistakes

- **Retrying 4xx errors** or retrying instantly in a tight loop.
- **No idempotency** for payments and orders.
- **Crashing on unknown JSON fields** or missing optional fields.
- **Using DTOs as UI models.**
- **Blocking the main thread** with synchronous calls.

## Try it

Your app's server team adds a field to the product JSON and renames `price_cents` to `price` with a new structure in API v2. How do you keep old app versions working and migrate?

Possible answer: old app versions keep calling v1, so the server must keep v1 working (or keep sending the old field) for as long as old versions are in use; new app versions call v2 with updated DTOs, mapped to the same domain model in the repository so the rest of the app doesn't change; `ignoreUnknownKeys` already protects against added fields; use default values for optional fields; monitor which app versions still call v1 before retiring it, and use Play's in-app updates to encourage upgrades.

## Summary

- Retrofit with OkHttp and kotlinx.serialization provides typed, suspendable API calls; keep DTOs separate from other models.
- Classify failures: don't retry client errors; retry server errors and timeouts with exponential backoff and jitter.
- Use idempotency keys for state-changing requests, timeouts everywhere and cached data first.

## Key terms

- **Retrofit:** A library that turns annotated interfaces into HTTP clients.
- **DTO:** Data transfer object, a model matching the network format.
- **Exponential backoff:** Increasing delays between retries.
- **Jitter:** Random variation added to retry delays to avoid synchronized retries.
- **Idempotency key:** A unique key letting the server recognise repeated requests.
