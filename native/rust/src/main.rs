use axum::{routing::post, Json, Router};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};

#[derive(Debug, Deserialize)]
struct GatewayRequest {
    query: String,
    #[serde(default)]
    cars: Vec<Value>,
}

#[derive(Debug, Serialize)]
struct GatewayResponse {
    status: String,
    normalized_query: String,
    car_count: usize,
}

async fn normalize(Json(payload): Json<GatewayRequest>) -> Json<GatewayResponse> {
    Json(GatewayResponse {
        status: "ok".to_string(),
        normalized_query: payload.query.trim().to_lowercase(),
        car_count: payload.cars.len(),
    })
}

#[tokio::main]
async fn main() {
    let app = Router::new().route("/normalize", post(normalize));

    let _ = json!({
        "message": "Rust gateway example ready",
    });

    let listener = tokio::net::TcpListener::bind("127.0.0.1:4040")
        .await
        .expect("failed to bind Rust gateway");

    axum::serve(listener, app).await.expect("Rust gateway failed");
}
