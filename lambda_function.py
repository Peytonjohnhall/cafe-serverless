import json
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3

TABLE_NAME = os.environ.get("TABLE_NAME", "CafeOrders")
table = boto3.resource("dynamodb").Table(TABLE_NAME)

MENU = [
	{"item": "Espresso", "price": Decimal("2.50")},
	{"item": "Latte", "price": Decimal("4.25")},
	{"item": "Cappuccino", "price": Decimal("4.00")},
	{"item": "Croissant", "price": Decimal("3.25")},
	{"item": "Muffin", "price": Decimal("2.75")},
]
PRICES = {m["item"]: m["price"] for m in MENU}


def to_json(value):
	if isinstance(value, Decimal):
		return float(value)
	raise TypeError("Not serialisable")


def respond(status, body):
	headers = {"Content-Type": "application/json"}
	text = json.dumps(body, default=to_json)
	return {"statusCode": status, "headers": headers, "body": text}


def create_order(event):
	try:
		data = json.loads(event.get("body") or "{}")
		quantity = int(data.get("quantity", 1))
	except (ValueError, TypeError):
		return respond(400, {"error": "Invalid JSON body"})
	item = data.get("item")
	if item not in PRICES or quantity < 1:
		return respond(400, {"error": "Bad item or quantity"})
	order = {
		"orderId": str(uuid.uuid4()),
		"customer": data.get("customer", "guest"),
		"item": item,
		"quantity": quantity,
		"total": PRICES[item] * quantity,
		"createdAt": datetime.now(timezone.utc).isoformat(),
	}
	table.put_item(Item=order)
	return respond(201, order)


def lambda_handler(event, context):
	route = event.get("routeKey", "")
	if route == "GET /menu":
		return respond(200, MENU)
	if route == "POST /orders":
		return create_order(event)
	if route == "GET /orders":
		items = table.scan().get("Items", [])
		return respond(200, items)
	if route == "GET /orders/{orderId}":
		order_id = event["pathParameters"]["orderId"]
		result = table.get_item(Key={"orderId": order_id})
		if "Item" not in result:
			return respond(404, {"error": "Order not found"})
		return respond(200, result["Item"])
	return respond(404, {"error": "Route not found"})
