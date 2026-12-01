USE Midea_UAE_BI;
GO

/*
    Midea UAE BI - Inventory Shortage Analysis
    Uses the current inventory snapshot fields used by the n8n workflow:
      snapshot_date, warehouse_id, warehouse_emirate, product_id,
      available_qty, in_transit_qty, safety_stock_qty,
      inventory_arithmetic_valid.

    The queries use the latest snapshot and exclude rows flagged as invalid.
*/

-- 1. Latest valid inventory snapshot date
SELECT
    MAX(snapshot_date) AS LatestInventorySnapshotDate
FROM dbo.Inventory_Snapshot
WHERE inventory_arithmetic_valid = 1;
GO

-- 2. Warehouse-level shortage summary for the latest valid snapshot
WITH LatestSnapshot AS
(
    SELECT MAX(snapshot_date) AS snapshot_date
    FROM dbo.Inventory_Snapshot
    WHERE inventory_arithmetic_valid = 1
),
LatestInventory AS
(
    SELECT
        i.snapshot_date,
        i.warehouse_id,
        i.warehouse_emirate,
        i.product_id,
        i.available_qty,
        i.in_transit_qty,
        i.safety_stock_qty,
        i.available_qty + i.in_transit_qty AS projected_stock
    FROM dbo.Inventory_Snapshot AS i
    INNER JOIN LatestSnapshot AS s
        ON i.snapshot_date = s.snapshot_date
    WHERE i.inventory_arithmetic_valid = 1
)
SELECT
    snapshot_date,
    warehouse_id,
    warehouse_emirate,
    COUNT(*) AS ProductsBelowSafetyStock,
    SUM(available_qty) AS TotalAvailableQty,
    SUM(in_transit_qty) AS TotalInTransitQty,
    SUM(safety_stock_qty) AS TotalSafetyStockQty,
    SUM(safety_stock_qty - projected_stock) AS TotalReplenishmentGap
FROM LatestInventory
WHERE projected_stock < safety_stock_qty
GROUP BY snapshot_date, warehouse_id, warehouse_emirate
ORDER BY TotalReplenishmentGap DESC;
GO

-- 3. Product-level shortages for the latest valid snapshot
WITH LatestSnapshot AS
(
    SELECT MAX(snapshot_date) AS snapshot_date
    FROM dbo.Inventory_Snapshot
    WHERE inventory_arithmetic_valid = 1
)
SELECT
    i.snapshot_date,
    i.warehouse_id,
    i.warehouse_emirate,
    i.product_id,
    i.available_qty,
    i.in_transit_qty,
    i.safety_stock_qty,
    i.available_qty + i.in_transit_qty AS projected_stock,
    i.safety_stock_qty -
        (i.available_qty + i.in_transit_qty) AS replenishment_gap,
    CASE
        WHEN i.available_qty + i.in_transit_qty = 0
            THEN 'Critical - No Projected Stock'
        WHEN i.available_qty + i.in_transit_qty < i.safety_stock_qty
            THEN 'Below Safety Stock'
        ELSE 'Sufficient Stock'
    END AS stock_status
FROM dbo.Inventory_Snapshot AS i
CROSS JOIN LatestSnapshot AS s
WHERE i.inventory_arithmetic_valid = 1
  AND i.snapshot_date = s.snapshot_date
  AND i.available_qty + i.in_transit_qty < i.safety_stock_qty
ORDER BY
    replenishment_gap DESC,
    i.warehouse_id,
    i.product_id;
GO

-- 4. Overall shortage metrics for the latest valid snapshot
WITH LatestSnapshot AS
(
    SELECT MAX(snapshot_date) AS snapshot_date
    FROM dbo.Inventory_Snapshot
    WHERE inventory_arithmetic_valid = 1
),
LatestInventory AS
(
    SELECT
        i.available_qty,
        i.in_transit_qty,
        i.safety_stock_qty,
        i.available_qty + i.in_transit_qty AS projected_stock
    FROM dbo.Inventory_Snapshot AS i
    CROSS JOIN LatestSnapshot AS s
    WHERE i.inventory_arithmetic_valid = 1
      AND i.snapshot_date = s.snapshot_date
)
SELECT
    COUNT(*) AS InventoryProductWarehouseCombinations,
    SUM(CASE
        WHEN projected_stock < safety_stock_qty THEN 1
        ELSE 0
    END) AS ShortageCombinations,
    SUM(CASE
        WHEN projected_stock < safety_stock_qty
        THEN safety_stock_qty - projected_stock
        ELSE 0
    END) AS TotalReplenishmentGap,
    SUM(CASE
        WHEN projected_stock = 0 THEN 1
        ELSE 0
    END) AS ZeroProjectedStockCombinations
FROM LatestInventory;
GO
