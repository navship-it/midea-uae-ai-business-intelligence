
USE Midea_UAE_BI;
GO

-- MONTHLY SALES PERFORMANCE
-- Undated records are excluded.

SELECT
    YEAR([month]) AS SalesYear,
    FORMAT([month], 'MMM-yy') AS SalesMonth,

    COUNT(*) AS NumberOfRecords,

    SUM(actual_sales_aed) AS ActualSalesAED,

    SUM(target_sales_aed) AS TargetSalesAED,

    SUM(actual_sales_aed) -
    SUM(target_sales_aed) AS SalesGapAED,

    CAST(
        100.0 * SUM(actual_sales_aed) /
        NULLIF(SUM(target_sales_aed), 0)
        AS DECIMAL(10,2)
    ) AS AchievementPercentage

FROM dbo.Sales_Performance

WHERE [month] IS NOT NULL

GROUP BY
    YEAR([month]),
    MONTH([month]),
    FORMAT([month], 'MMM-yy')

ORDER BY
    SalesYear,
    MONTH([month]);
GO


-- TERRITORY AND CHANNEL PERFORMANCE

SELECT
    'Territory' AS AnalysisType,
    sales_territory AS BusinessSegment,

    COUNT(*) AS NumberOfRecords,

    SUM(actual_sales_aed) AS ActualSalesAED,

    SUM(target_sales_aed) AS TargetSalesAED,

    SUM(actual_sales_aed) -
    SUM(target_sales_aed) AS SalesGapAED,

    CAST(
        100.0 * SUM(actual_sales_aed) /
        NULLIF(SUM(target_sales_aed), 0)
        AS DECIMAL(10,2)
    ) AS AchievementPercentage

FROM dbo.Sales_Performance
WHERE [month] IS NOT NULL

GROUP BY sales_territory

UNION ALL

SELECT
    'Channel' AS AnalysisType,
    sales_channel AS BusinessSegment,

    COUNT(*) AS NumberOfRecords,

    SUM(actual_sales_aed) AS ActualSalesAED,

    SUM(target_sales_aed) AS TargetSalesAED,

    SUM(actual_sales_aed) -
    SUM(target_sales_aed) AS SalesGapAED,

    CAST(
        100.0 * SUM(actual_sales_aed) /
        NULLIF(SUM(target_sales_aed), 0)
        AS DECIMAL(10,2)
    ) AS AchievementPercentage

FROM dbo.Sales_Performance
WHERE [month] IS NOT NULL

GROUP BY sales_channel

ORDER BY AnalysisType, AchievementPercentage;
GO


-- INVENTORY SHORTAGE ANALYSIS

SELECT
    warehouse_id,
    COUNT(*) AS ProductCount,

    SUM(on_hand_qty) AS TotalOnHand,

    SUM(reserved_qty) AS TotalReserved,

    SUM(available_qty) AS TotalAvailable,

    SUM(safety_stock_qty) AS TotalSafetyStock,

    SUM(
        CASE
            WHEN available_qty < safety_stock_qty
            THEN 1 ELSE 0
        END
    ) AS ProductsBelowSafetyStock,

    SUM(
        CASE
            WHEN available_qty < safety_stock_qty
            THEN safety_stock_qty - available_qty
            ELSE 0
        END
    ) AS TotalSafetyStockGap

FROM dbo.Inventory_Snapshot

GROUP BY warehouse_id

ORDER BY ProductsBelowSafetyStock DESC;
GO


-- PRODUCT-LEVEL INVENTORY SHORTAGE ANALYSIS

SELECT
    warehouse_id,
    product_id,
    on_hand_qty,
    reserved_qty,
    available_qty,
    safety_stock_qty,

    safety_stock_qty - available_qty
        AS shortage_units,

    CASE
        WHEN available_qty = 0 THEN 'Out of Stock'
        WHEN available_qty < safety_stock_qty THEN 'Below Safety Stock'
        ELSE 'Sufficient Stock'
    END AS stock_status

FROM dbo.Inventory_Snapshot

WHERE available_qty < safety_stock_qty

ORDER BY
    shortage_units DESC,
    warehouse_id;
GO


-- AFTER-SALES SLA PERFORMANCE BY PRIORITY

SELECT
    priority,

    COUNT(*) AS TotalTickets,

    SUM(
        CASE WHEN resolution_hours IS NOT NULL
             THEN 1 ELSE 0 END
    ) AS TicketsWithRecordedResolution,

    SUM(
        CASE WHEN resolution_hours > sla_hours
             THEN 1 ELSE 0 END
    ) AS SLABreaches,

    CAST(
        100.0 * SUM(
            CASE WHEN resolution_hours > sla_hours
                 THEN 1 ELSE 0 END
        ) /
        NULLIF(
            SUM(
                CASE WHEN resolution_hours IS NOT NULL
                     THEN 1 ELSE 0 END
            ), 0
        )
        AS DECIMAL(10,2)
    ) AS BreachPercentage

FROM dbo.After_Sales_Tickets

GROUP BY priority

ORDER BY SLABreaches DESC;
GO


-- AFTER-SALES SLA PERFORMANCE BY SERVICE TEAM

SELECT
    service_team,

    COUNT(*) AS TotalTickets,

    SUM(
        CASE WHEN resolution_hours IS NOT NULL
             THEN 1 ELSE 0 END
    ) AS TicketsWithRecordedResolution,

    SUM(
        CASE WHEN resolution_hours > sla_hours
             THEN 1 ELSE 0 END
    ) AS SLABreaches,

    CAST(
        100.0 * SUM(
            CASE WHEN resolution_hours > sla_hours
                 THEN 1 ELSE 0 END
        ) /
        NULLIF(
            SUM(
                CASE WHEN resolution_hours IS NOT NULL
                     THEN 1 ELSE 0 END
            ), 0
        )
        AS DECIMAL(10,2)
    ) AS BreachPercentage

FROM dbo.After_Sales_Tickets

GROUP BY service_team

ORDER BY SLABreaches DESC;
GO


-- SLA BREACHES BY ISSUE TYPE AND PRIORITY

SELECT
    issue_type,
    priority,

    COUNT(*) AS TotalTickets,

    SUM(
        CASE WHEN resolution_hours IS NOT NULL
             THEN 1 ELSE 0 END
    ) AS RecordedResolutions,

    SUM(
        CASE WHEN resolution_hours > sla_hours
             THEN 1 ELSE 0 END
    ) AS SLABreaches,

    CAST(
        AVG(
            CASE
                WHEN resolution_hours IS NOT NULL
                THEN resolution_hours
            END
        ) AS DECIMAL(10,2)
    ) AS AverageResolutionHours

FROM dbo.After_Sales_Tickets

GROUP BY
    issue_type,
    priority

ORDER BY
    SLABreaches DESC;
GO

-- OVERALL AFTER-SALES SLA SUMMARY

SELECT
    COUNT(*) AS TotalTickets,

    SUM(CASE
        WHEN resolution_hours IS NOT NULL THEN 1
        ELSE 0
    END) AS RecordedResolutions,

    SUM(CASE
        WHEN resolution_hours IS NULL THEN 1
        ELSE 0
    END) AS MissingResolutionHours,

    SUM(CASE
        WHEN resolution_hours > sla_hours THEN 1
        ELSE 0
    END) AS SLABreaches,

    CAST(
        100.0 * SUM(CASE
            WHEN resolution_hours > sla_hours THEN 1
            ELSE 0
        END)
        / NULLIF(SUM(CASE
            WHEN resolution_hours IS NOT NULL THEN 1
            ELSE 0
        END), 0)
        AS DECIMAL(10,2)
    ) AS OverallBreachPercentage

FROM dbo.After_Sales_Tickets;

GO

-- INVESTIGATE TICKETS WITH MISSING RESOLUTION HOURS

-- INVESTIGATE TICKETS WITH MISSING RESOLUTION HOURS

SELECT
    ticket_status,
    priority,
    COUNT(*) AS TicketCount,

    SUM(CASE
        WHEN closed_at IS NULL THEN 1
        ELSE 0
    END) AS MissingClosingDate,

    SUM(CASE
        WHEN closed_at IS NOT NULL THEN 1
        ELSE 0
    END) AS HasClosingDate

FROM dbo.After_Sales_Tickets

WHERE resolution_hours IS NULL

GROUP BY
    ticket_status,
    priority

ORDER BY
    ticket_status,
    priority;

GO

-- OPEN AND IN-PROGRESS TICKET AGEING

SELECT
    ticket_status,
    priority,
    COUNT(*) AS TicketCount,

    SUM(CASE
        WHEN DATEDIFF(HOUR, opened_at, GETDATE()) > sla_hours
        THEN 1 ELSE 0
    END) AS CurrentlyBeyondSLA,

    SUM(CASE
        WHEN DATEDIFF(HOUR, opened_at, GETDATE()) <= sla_hours
        THEN 1 ELSE 0
    END) AS WithinSLA,

    CAST(
        AVG(CAST(DATEDIFF(HOUR, opened_at, GETDATE()) AS FLOAT))
        AS DECIMAL(10,2)
    ) AS AverageAgeHours

FROM dbo.After_Sales_Tickets

WHERE resolution_hours IS NULL

GROUP BY
    ticket_status,
    priority

ORDER BY
    priority,
    ticket_status;

GO