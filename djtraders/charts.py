"""
Chart helpers: they turn order lines into pandas DataFrames and DataFrames into
Plotly chart HTML, so the customer, employee and supplier pages all draw their
charts the same way. A model method (for example Customer.annual_revenue_plot)
pulls its order lines out of the database with lines_frame, groups them with
pandas, and hands the result to bar_figure or line_figure.

Revenue is each line's unit_price * quantity * (1 - discount), the same formula
as OrderDetail.line_total -- not Product.unit_price, which is today's list price
and ignores discounts and any price change since the order was placed.
"""

import numpy as np
import pandas as pd
import plotly.express as px
from plotly.colors import qualitative

# region [WHY] one fixed color per bar
# A bar chart gives each x value its own color, picked by position in a stable
# ordering (bar_figure), so the same category or product keeps its color in every
# chart. With more bars than colors, the colors repeat. Any of Plotly's built-in
# qualitative palettes works here; see https://plotly.com/python/colors/
# endregion
CHART_COLORS = qualitative.Set3

# The dashed trend lines of the Revenue charts, one per ml.py method: the name in the legend and a
# color that stays distinct from the bars.
TREND_NAMES = {"line": "Straight line", "forest": "Random forest", "average": "3-month average"}
TREND_COLORS = {"line": "#444444", "forest": "#d55e00", "average": "#0072b2"}


def lines_frame(lines, extra=None):
    """
    Turns a queryset of OrderDetail rows into a DataFrame, one row per line, with
    the columns the charts group on: order_id, order_date, year, month,
    product_name, category_name, customer_name, quantity and revenue (empty when
    there are no lines). .values() asks the database for just those columns as
    plain dicts instead of building a model object per row.

    extra adds columns a particular chart needs, as {column name: field path}, for
    example {"discontinued": "product__discontinued"}. Only ask for what the viewer
    may see: every column asked for is in the frame the chart is built from.
    """
    extra = extra or {}
    rows = lines.values(
        "order_id",
        "order__order_date",
        "order__customer__company_name",
        "product__product_name",
        "product__category__category_name",
        "unit_price",
        "quantity",
        "discount",
        *extra.values(),
    )
    frame = pd.DataFrame(list(rows))
    if frame.empty:
        return frame
    frame = frame.rename(columns={path: name for name, path in extra.items()})
    frame = frame.rename(columns={
        "order__order_date": "order_date",
        "order__customer__company_name": "customer_name",
        "product__product_name": "product_name",
        "product__category__category_name": "category_name",
    })
    frame["order_date"] = pd.to_datetime(frame["order_date"])
    frame["year"] = frame["order_date"].dt.year
    frame["month"] = frame["order_date"].dt.month
    frame["revenue"] = frame["unit_price"] * frame["quantity"] * (1 - frame["discount"])
    frame["category_name"] = frame["category_name"].fillna("Uncategorized")
    frame["customer_name"] = frame["customer_name"].fillna("Unknown customer")
    return frame


def figure_html(figure):
    """
    Turns a Plotly figure into an HTML <div> plus the small <script> that draws
    it. include_plotlyjs=False leaves the ~4 MB plotly.js library out of every
    chart; the page loads it once itself.
    """
    # The chart title is styled like a card title in the page (Bootstrap's h5: 20px, dark
    # text, flush left in the card), so a chart and an HTML card heading look alike.
    figure.update_layout(
        template="plotly_white", margin={"l": 40, "r": 20, "t": 50, "b": 40},
        title={"x": 0, "xref": "container", "xanchor": "left", "font": {"size": 20, "color": "#212529", "family": '"Segoe UI", Tahoma, "Trebuchet MS", sans-serif'}},
    )
    return figure.to_html(full_html=False, include_plotlyjs=False)


def _color_map(names):
    """Maps each distinct name to a CHART_COLORS entry by its position in sorted order (repeating once the palette runs out)."""
    ordered = sorted(set(names), key=str)
    return {name: CHART_COLORS[i % len(CHART_COLORS)] for i, name in enumerate(ordered)}


def bar_figure(data, category, value, title, labels, color_names=None,
               horizontal=False, height=None, trend=True, text=None, hover=None, trends=None):
    """
    Builds one bar chart with Plotly Express: a bar per row of data, each bar its
    own color (CHART_COLORS) and labeled with its value, plus (trend=True) a
    dashed least-squares trend line over the bars.

    data is a DataFrame already in display order; category is the column of bar
    names and value the column of bar lengths. labels names the axes, and
    color_names is the full set of names to take colors from, so a chart showing
    only the top ten products keeps the colors it has in a chart showing all of
    them.

    The trend line (np.polyfit, degree 1, clamped at zero) says something about
    time-ordered bars such as months or years; bars sorted by size pass
    trend=False. text replaces the bar labels, and hover replaces the hover box's
    text (one string per bar, with <br> for line breaks). height is always
    explicit: left unset, Plotly sizes to its container, and inside an
    equal-height card the chart would collapse.

    trends (Module 4) replaces the straight line with other lines: a list of
    (name, values, color), one value per bar -- see TREND_NAMES and ml.py.
    """
    colors = _color_map(data[category] if color_names is None else color_names)
    names = list(data[category])
    values = list(data[value])
    if text is None:
        text = [f"{v:,.0f}" if value == "quantity" else f"${v:,.0f}" for v in values]

    # px.bar draws the bars and names the axes from labels.
    x, y = (value, category) if horizontal else (category, value)
    figure = px.bar(data, x=x, y=y, orientation="h" if horizontal else "v",
                    title=title, labels=labels, height=height or 420)

    # One color per bar, a label at the end of each bar, and a hover box that shows
    # the bar's name and label (without a hovertemplate Plotly prints raw axis numbers).
    tip = "<b>%{y}</b><br>%{text}<extra></extra>" if horizontal else "<b>%{x}</b><br>%{text}<extra></extra>"
    figure.update_traces(
        marker_color=[colors[name] for name in names], text=text, textposition="outside",
        cliponaxis=False, textfont_size=11, customdata=hover,
        hovertemplate="%{customdata}<extra></extra>" if hover is not None else tip,
    )

    prefix = "" if value == "quantity" else "$"
    if trends is None and trend and len(values) >= 2:
        slope, intercept = np.polyfit(np.arange(len(values)), values, 1)
        trends = [("Trend", list(np.maximum(slope * np.arange(len(values)) + intercept, 0)), "#444444")]
    for trend_name, trend_values, trend_color in trends or []:
        line = {"mode": "lines", "name": trend_name, "line": {"color": trend_color, "width": 2, "dash": "dash"},
                "hovertemplate": trend_name + ": " + prefix + "%{y:,.0f}<extra></extra>"}
        figure.add_scatter(**({"x": trend_values, "y": names} if horizontal else {"x": names, "y": trend_values}), **line)

    # Stretch the value axis past the longest bar so the labels fit; long labels
    # ("$56,526 (10.7%)") need more room than short ones.
    room = 1.25 if max(len(label) for label in text) <= 8 else 1.55
    if not horizontal and room > 1.25:
        # Plotly shrinks a label that is wider than its bar (constraintext), which makes
        # long labels on narrow columns unreadable; tilt them and let them overhang.
        figure.update_traces(textangle=-45, constraintext="none", textfont_size=13, selector={"type": "bar"})
        room = 1.9
        figure.update_xaxes(range=[-0.9, len(names) - 0.4])  # room at the left so the first label clears the axis
    (figure.update_xaxes if horizontal else figure.update_yaxes)(range=[0, max(values) * room])
    figure.update_layout(bargap=0.2, legend={"orientation": "h", "yanchor": "bottom", "y": 1.0, "xanchor": "right", "x": 1.0})
    if not horizontal:
        figure.update_xaxes(type="category")
    return figure_html(figure)


def line_figure(data, x, y, title, labels, height=360, hover=None):
    """
    Builds one line chart with Plotly Express, with a marker on each point, for
    values in time order such as revenue by month (bars suit separate groups, a
    line suits a sequence). data is a DataFrame already in time order; x is the
    column of point names and y the column of values.

    The line is smoothed (line_shape="spline"), so between two markers it can dip
    a little; the markers stay on the real values. Like bar_figure it takes hover
    text and ends in figure_html. The value axis starts at zero so a quiet month
    looks quiet, and the x names are categories so Plotly keeps them in the order
    given.
    """
    figure = px.line(data, x=x, y=y, markers=True, line_shape="spline", title=title, labels=labels, height=height)
    figure.update_traces(line={"color": CHART_COLORS[0], "width": 3, "smoothing": 0.8}, marker={"size": 7},
                         customdata=hover, hovertemplate="%{customdata}<extra></extra>", showlegend=False)
    figure.update_xaxes(type="category")
    figure.update_yaxes(rangemode="tozero", tickprefix="$")
    return figure_html(figure)


def top_with_other(data, category, value, count):
    """
    The `count` largest rows of data by value, largest first, plus one "Other" row
    adding up the rest when there are any. A pie is only readable with a few
    slices, so pie_figure is fed this.
    """
    ordered = data.sort_values(value, ascending=False)
    top = ordered.head(count)
    if len(ordered) > count:
        other = pd.DataFrame({category: ["Other"], value: [ordered[value].iloc[count:].sum()]})
        top = pd.concat([top, other], ignore_index=True)
    return top


def pie_figure(data, category, value, title, color_names=None, height=420, money=True):
    """
    Builds one pie chart with Plotly Express: a slice per row of data, colored like
    the bar charts (a name keeps its color; "Other" is gray) and labeled with its
    percent. The hover box shows the name, its value and its percent: dollars by
    default, or a plain count with money=False (units). Use top_with_other first so
    there are few slices.
    """
    colors = _color_map(data[category] if color_names is None else color_names)
    colors["Other"] = "lightgray"
    figure = px.pie(data, names=category, values=value, title=title, height=height,
                    color=category, color_discrete_map=colors)
    figure.update_traces(sort=False, textinfo="percent",
                         hovertemplate="<b>%{label}</b><br>" + ("$" if money else "") + "%{value:,.0f} (%{percent})<extra></extra>")
    return figure_html(figure)

