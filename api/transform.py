# Pykumu - https://github.com/sailuh/pykumu
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Table transformations applied before causal search (time lag, NPN)."""

import numpy as np
import pandas as pd
from pandas import DataFrame
from scipy.stats import norm, rankdata


def add_time_lag(table: DataFrame, lag_cols, group_col=None, order_col="start"):
    """Add a next-window copy of each lag column, named with a ``2`` suffix.

    :param table: Table with one row per time window.
    :param lag_cols: Columns to copy from the next window.
    :param group_col: Column that splits the table into separate timelines
        (e.g. ``cve_id``). ``None`` treats the table as one timeline.
    :param order_col: Column used to sort each timeline.
    :returns: DataFrame with the ``<col>2`` columns added.
    """
    lag_cols = [c for c in lag_cols if c in table.columns]

    def _lag_one(timeline):
        timeline = timeline.sort_values(order_col)
        if len(timeline) < 2:
            timeline = timeline.copy()
            for col in lag_cols:
                timeline[col + "2"] = np.nan
            return timeline
        current = timeline.iloc[:-1].reset_index(drop=True)
        future = timeline[lag_cols].iloc[1:].reset_index(drop=True)
        future.columns = [col + "2" for col in lag_cols]
        return pd.concat([current, future], axis=1)

    if group_col and group_col in table.columns:
        pieces = [_lag_one(grp) for _, grp in table.groupby(group_col, sort=False)]
        return pd.concat(pieces, ignore_index=True)
    return _lag_one(table)


def npn(data: DataFrame):
    """Non-paranormal transformation, matching R's ``huge::npn`` default.

    :param data: Table of numeric columns only.
    :returns: DataFrame with the same columns, transformed.
    :raises ValueError: If any column is not numeric.
    """
    text_cols = list(data.select_dtypes(exclude="number").columns)
    if text_cols:
        raise ValueError(f"These columns are not numbers: {text_cols}. "
                         "Add them to columns: drop in your config file.")

    n = len(data)
    result = data.copy()
    for col in data.columns:
        result[col] = norm.ppf(rankdata(data[col]) / (n + 1))
    for col in result.columns:
        s = result[col].std(ddof=1)
        if not np.isfinite(s) or s == 0:
            s = 1.0
        result[col] = result[col] / s
    return result
