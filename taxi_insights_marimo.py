import marimo as mo

app = mo.App()


@app.cell
def _():
    import marimo as mo
    import ibis
    import altair as alt
    return mo, ibis, alt


@app.cell
def _(ibis):
    # Connect directly to DuckDB in read-only mode (avoids write-lock conflicts)
    con = ibis.duckdb.connect("taxi_pipeline.duckdb", read_only=True)

    # Expose main trips table (schema: nyc_taxi_data)
    trips = con.table("nyc_taxi_trips", database="nyc_taxi_data")

    return con, trips


@app.cell
def _(trips):
    # Basic stats (rows, date range)
    total_rows_expr = trips.count()
    date_range_expr = trips.aggregate(
        min_pickup=trips.trip_pickup_date_time.min(),
        max_pickup=trips.trip_pickup_date_time.max(),
    )

    total_rows = int(total_rows_expr.execute())
    date_range = date_range_expr.execute().iloc[0]

    return total_rows, date_range


@app.cell
def _(mo, total_rows, date_range):
    # Summary text
    start = date_range["min_pickup"]
    end = date_range["max_pickup"]
    summary = mo.md(
        f"""
        # NYC Taxi – June 2009 sample

        **Total trips:** {total_rows:,}
        **Date range:** {start} → {end}
        """
    )
    return summary


@app.cell
def _(trips, alt, ibis):
    # Chart 1: payment type distribution
    payment_expr = (
        trips.group_by(trips.payment_type)
        .aggregate(count=trips.count())
        .order_by(ibis.desc("count"))
    )
    payment_df = payment_expr.execute()

    payment_chart = (
        alt.Chart(payment_df)
        .mark_bar()
        .encode(
            x=alt.X("payment_type:N", title="Payment type"),
            y=alt.Y("count:Q", title="Number of trips"),
            tooltip=["payment_type", "count"],
        )
        .properties(title="Trips by payment type")
    )
    return payment_chart


@app.cell
def _(trips, alt):
    # Chart 2: trip distance distribution
    # Clip very long trips for a clearer histogram
    dist_expr = trips.filter(trips.trip_distance <= 20)["trip_distance"]
    dist_df = dist_expr.execute()

    distance_chart = (
        alt.Chart(dist_df)
        .mark_bar()
        .encode(
            x=alt.X(
                "trip_distance:Q",
                bin=alt.Bin(maxbins=40),
                title="Trip distance (miles, ≤ 20)",
            ),
            y=alt.Y("count():Q", title="Number of trips"),
        )
        .properties(title="Trip distance distribution (capped at 20 miles)")
    )
    return distance_chart


@app.cell
def _(trips, alt):
    # Chart 3: tips vs. fare scatter (sample)
    sample_expr = trips[["fare_amt", "tip_amt"]].filter(
        (trips.fare_amt > 0) & (trips.tip_amt >= 0)
    ).limit(2000)
    sample_df = sample_expr.execute()

    tip_fare_chart = (
        alt.Chart(sample_df)
        .mark_circle(opacity=0.4)
        .encode(
            x=alt.X("fare_amt:Q", title="Fare amount ($)"),
            y=alt.Y("tip_amt:Q", title="Tip amount ($)"),
            tooltip=["fare_amt", "tip_amt"],
        )
        .properties(title="Tip vs. fare (sample of trips)")
    )
    return tip_fare_chart


@app.cell
def _(trips, alt, ibis):
    # Chart 4: average tip percentage by payment type
    tip_pct = trips.filter(trips.fare_amt > 0).mutate(
        tip_pct=trips.tip_amt / trips.fare_amt * 100.0
    )

    tip_pct_expr = (
        tip_pct.group_by(tip_pct.payment_type)
        .aggregate(avg_tip_pct=tip_pct.tip_pct.mean())
        .order_by(ibis.desc("avg_tip_pct"))
    )
    tip_pct_df = tip_pct_expr.execute()

    tip_pct_chart = (
        alt.Chart(tip_pct_df)
        .mark_bar()
        .encode(
            x=alt.X("payment_type:N", title="Payment type"),
            y=alt.Y("avg_tip_pct:Q", title="Average tip (%)"),
            tooltip=["payment_type", alt.Tooltip("avg_tip_pct:Q", format=".2f")],
        )
        .properties(title="Average tip percentage by payment type")
    )
    return tip_pct_chart


@app.cell
def _(trips, alt):
    # Chart 5: trips over time (per hour)
    trips_with_hour = trips.mutate(pickup_hour=trips.trip_pickup_date_time.truncate("hour"))
    hourly_expr = (
        trips_with_hour
        .group_by("pickup_hour")
        .aggregate(trip_count=trips_with_hour.count())
    )

    hourly_df = hourly_expr.execute()

    hourly_chart = (
        alt.Chart(hourly_df)
        .mark_line()
        .encode(
            x=alt.X("pickup_hour:T", title="Pickup hour"),
            y=alt.Y("trip_count:Q", title="Number of trips"),
            tooltip=["pickup_hour", "trip_count"],
        )
        .properties(title="Trips per hour")
    )
    return hourly_chart


@app.cell
def _(mo, summary, payment_chart, distance_chart, tip_fare_chart, tip_pct_chart, hourly_chart):
    mo.vstack([
        summary,
        mo.hstack([payment_chart, tip_pct_chart]),
        mo.hstack([distance_chart, tip_fare_chart]),
        hourly_chart,
    ])
    return


if __name__ == "__main__":
    app.run()
