# UA ERP Auto Parts

MVP layer for an auto-parts company:

- 13 supplier cards with API endpoint metadata.
- Supplier offer table: supplier price, stock availability and computed store price with markup.
- Purchase orders with external supplier order IDs and tracking events.
- Warehouse storage codes/notes and receiving source.
- Sales orders with salesperson commission.
- SQL sales report by salesperson, product and period.

Real supplier/1C API connectors are intentionally represented by integration-ready fields and placeholder sync actions. Production connectors should be implemented per supplier API specification and credentials.
