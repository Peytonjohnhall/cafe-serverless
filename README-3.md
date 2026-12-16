# Café App: Serverless Implementation

Serverless version of the café ordering app, built with Amazon API Gateway (HTTP API), AWS Lambda (Python) and Amazon DynamoDB in us-east-1.

## Architecture

Customer → API Gateway (CafeOrderAPI) → Lambda (CafeOrderFunction) → DynamoDB (CafeOrders)

## Routes

| Method | Path | Purpose |
|---|---|---|
| GET | /menu | Return the café menu |
| POST | /orders | Create an order |
| GET | /orders | List all orders |
| GET | /orders/{orderId} | Return one order |

## Files

- `lambda_function.py`: Lambda handler for all four routes
- `iam-policy.json`: inline policy giving the Lambda role access to the CafeOrders table

## Example request

```bash
curl -X POST "$API/orders" -H "Content-Type: application/json" -d '{"customer": "Peyton", "item": "Latte", "quantity": 2}'
```

All AWS resources were deleted after the report was submitted, so the endpoint no longer responds.
