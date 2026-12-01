USE Midea_UAE_BI;
GO

/*
    Midea UAE BI - Consolidated Operations Reporting
    Purpose:
      Produce the operational KPI record used by the Midea UAE periodic
      management report.

    Definitions used in this script:
      - Sales: all dated records in dbo.Sales_Performance.
      - Delayed orders: rows whose order_status is 'Delayed'.
      - Overdue orders: past promised_delivery_date, not delivered,
        not cancelled, and actual_delivery_date is NULL.
      - Unresolved tickets: ticket_status is not Resolved or Closed.
      - P1 unresolved tickets: unresolved tickets with priority 'P1'.
      - SLA breaches: recorded resolution_hours greater than sla_hours.
      - Inventory: latest valid snapshot; projected stock is
        available_qty + in_transit_qty.

    Validate status labels against the live source data if your source
    system uses different wording.
*/

DECLARE @LatestSnapshotDate DATE;

SELECT
    @LatestSnapshotDate = MAX(CAST(snapshot_date AS DATE))
FROM dbo.Inventory_Snapshot
WHERE inventory_arithmetic_valid = 1;

;WITH SalesKPIs AS
(
    SELECT
        SUM(actual_sales_aed) AS sales_actual_aed,
        SUM(target_sales_aed) AS sales_target_aed
    FROM dbo.Sales_Performance
    WHERE [month] IS NOT NULL
),
OrderKPIs AS
(
    SELECT
        SUM(CASE
            WHEN order_status = 'Delayed' THEN 1
            ELSE 0
        END) AS delayed_orders_count,

        SUM(CASE
            WHEN promised_delivery_date < CAST(GETDATE() AS DATE)
             AND actual_delivery_date IS NULL
             AND order_status NOT IN ('Cancelled', 'Delivered')
            THEN 1
            ELSE 0
        END) AS overdue_orders_count
    FROM dbo.Sales_Orders
),
TicketKPIs AS
(
    SELECT
        SUM(CASE
            WHEN ticket_status NOT IN ('Resolved', 'Closed') THEN 1
            ELSE 0
        END) AS unresolved_tickets_count,

        SUM(CASE
            WHEN ticket_status NOT IN ('Resolved', 'Closed')
             AND priority = 'P1'
            THEN 1
            ELSE 0
        END) AS unresolved_p1_tickets_count,

        SUM(CASE
            WHEN resolution_hours > sla_hours THEN 1
            ELSE 0
        END) AS sla_breached_tickets_count
    FROM dbo.After_Sales_Tickets
),
InventoryKPIs AS
(
    SELECT
        COUNT(CASE
            WHEN available_qty + in_transit_qty < safety_stock_qty
            THEN 1
        END) AS inventory_shortage_combinations,

        SUM(CASE
            WHEN available_qty + in_transit_qty < safety_stock_qty
            THEN safety_stock_qty - (available_qty + in_transit_qty)
            ELSE 0
        END) AS total_replenishment_gap,

        SUM(CASE
            WHEN available_qty + in_transit_qty = 0 THEN 1
            ELSE 0
        END) AS zero_projected_stock_combinations
    FROM dbo.Inventory_Snapshot
    WHERE inventory_arithmetic_valid = 1
      AND CAST(snapshot_date AS DATE) = @LatestSnapshotDate
)
SELECT
    @LatestSnapshotDate AS inventory_snapshot_date,

    s.sales_actual_aed,
    s.sales_target_aed,

    CAST(
        100.0 * s.sales_actual_aed /
        NULLIF(s.sales_target_aed, 0)
        AS DECIMAL(10,2)
    ) AS sales_achievement_pct,

    CAST(
        s.sales_actual_aed - s.sales_target_aed
        AS DECIMAL(18,2)
    ) AS sales_variance_aed,

    o.delayed_orders_count,
    o.overdue_orders_count,

    t.unresolved_tickets_count,
    t.unresolved_p1_tickets_count,
    t.sla_breached_tickets_count,

    i.inventory_shortage_combinations,
    i.total_replenishment_gap,
    i.zero_projected_stock_combinations,

    (
        SELECT TOP (10)
            inv.warehouse_id,
            inv.warehouse_emirate,
            inv.product_id,
            inv.available_qty,
            inv.in_transit_qty,
            inv.safety_stock_qty,
            inv.available_qty + inv.in_transit_qty AS projected_stock,
            inv.safety_stock_qty -
                (inv.available_qty + inv.in_transit_qty) AS replenishment_gap
        FROM dbo.Inventory_Snapshot AS inv
        WHERE inv.inventory_arithmetic_valid = 1
          AND CAST(inv.snapshot_date AS DATE) = @LatestSnapshotDate
          AND inv.available_qty + inv.in_transit_qty < inv.safety_stock_qty
        ORDER BY
            inv.safety_stock_qty -
                (inv.available_qty + inv.in_transit_qty) DESC,
            inv.warehouse_id,
            inv.product_id
        FOR JSON PATH
    ) AS top_inventory_shortages_json

FROM SalesKPIs AS s
CROSS JOIN OrderKPIs AS o
CROSS JOIN TicketKPIs AS t
CROSS JOIN InventoryKPIs AS i;
GO

/*
    Optional validation queries
    Run these if you need to confirm the status labels used in the source.
*/

-- Order status distribution
SELECT order_status, COUNT(*) AS record_count
FROM dbo.Sales_Orders
GROUP BY order_status
ORDER BY record_count DESC;
GO

-- Ticket status and priority distribution
SELECT ticket_status, priority, COUNT(*) AS record_count
FROM dbo.After_Sales_Tickets
GROUP BY ticket_status, priority
ORDER BY ticket_status, priority;
GO
