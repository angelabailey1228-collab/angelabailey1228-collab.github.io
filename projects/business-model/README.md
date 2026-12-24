# Working capital under delayed payments

A profitable year can still leave a business unable to cover an April invoice. This model tracks the lowest month-end cash balance separately from annual operating surplus.

## Business plan

For a team developing a commercialization plan for sensor chip materials, I forecast revenue from contract processing and component sales separately. Each revenue stream used its own unit price, volume, and variable cost assumptions. I combined the two with fixed expenses and collection schedules to estimate financing needs over 2026–2030.

The team received the Grand Prize in the Shanghai Challenge Cup business plan competition. The forecasts were planning scenarios. The original assumptions, technical specifications, and financing schedules remain private.

## Reproduce the cash-flow calculation

[demo.py](demo.py) models a fictional exhibition contractor with two lines of business, booth installation and display rack sales. The example covers one year in arbitrary monetary units. Run it from this directory with the Python standard library.

```bash
python demo.py
```

| Collection lag | Annual operating surplus | Peak month-end shortfall | Peak month | Year-end receivables |
| --- | ---: | ---: | --- | ---: |
| Same month | 11,597 | 0 | None | 0 |
| 1 month | 11,597 | 1,970 | April | 6,700 |
| 3 months | 11,597 | 8,177 | August | 18,600 |

Moving from one to three months adds **6,207 units** to the peak funding requirement. The sales and cost schedules stay fixed. More of the year's sales remain in receivables.

The script starts with 600 units of cash and zero receivables. Customers pay in full after the specified lag and the business pays costs as incurred. An assertion checks that closing cash plus receivables equals opening cash plus operating surplus.

The month-end model omits taxes, inventory, capital expenditure, defaults, and cash swings within a month.

[Project index](../../README.md)
