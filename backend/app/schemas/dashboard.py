from decimal import Decimal

from pydantic import BaseModel


class DashboardSummary(BaseModel):

    total_revenue: Decimal
    gross_profit: Decimal
    total_orders: int
    completed_orders: int
    active_customers: int
    average_order_value: Decimal
    units_sold: int


class RevenueTrend(BaseModel):

    month: str
    revenue: Decimal
    gross_profit: Decimal


class TopProduct(BaseModel):

    product_name: str
    sku: str
    revenue: Decimal
    units_sold: int


class DashboardResponse(BaseModel):

    currency: str = "INR"

    summary: DashboardSummary

    revenue_trends: list[RevenueTrend]

    top_products: list[TopProduct]
