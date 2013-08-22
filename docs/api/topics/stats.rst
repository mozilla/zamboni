======================
Marketplace Statistics
======================

These endpoints supply statistical data for various aspects of the
Marketplace. This is a read-only resource intended for consumption by
various charting libraries.


Global Statistics
=================

.. http:get:: /api/v1/stats/global/(string:metric)/

    Get data for the given metric.

    .. note:: Authentication is required.

    **Request**:

    :param start: The starting date in "YYYY-MM-DD" format.
    :param end: The ending date in "YYYY-MM-DD" format.
    :param interval: The interval. One of the following: 'day', 'week',
                     'month', 'quarter', 'year'.
    :param _user: A valid user token.

    Depending on the metric there may be other parameters.

    **Response**:

    .. code-block:: json

         {
            "objects": [
                {
                    "count": 12,
                    "date": "2013-08-01"
                },
                {
                    "count": 25,
                    "date": "2013-08-02"
                },
                {
                    "count": 32,
                    "date": "2013-08-03"
                },
                {
                    "count": 4,
                    "date": "2013-08-04"
                },
                ...
            ]
        }

Metrics
-------

Current metrics provided are:

Apps added by packaging type
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The number of apps added each day over time, filtered by package type.

.. http:get:: /api/v1/stats/global/apps_added_by_package/

    **Request**:

    Along with the above arguments, this also takes:

    :param region: Filter by the provided region code (e.g. "us").
    :param packaging_type: Filter by the packaging type. One of 'hosted',
        'packaged'.

Apps added by premium type
~~~~~~~~~~~~~~~~~~~~~~~~~~

The number of apps added each day over time, filtered by premium type.

.. http:get:: /api/v1/stats/global/apps_added_by_premium/

    **Request**:

    Along with the above arguments, this also takes:

    :param region: Filter by the provided region code (e.g. "us").
    :param premium_type: Filter by the premium type. One of 'free',
        'free-inapp', 'premium', 'premium-inapp', 'other'.

Total developers
~~~~~~~~~~~~~~~~

The total number of developers over time.

.. http:get:: /api/v1/stats/global/total_developers/

Total visits
~~~~~~~~~~~~

The total number of visits to Marketplace over time.

.. http:get:: /api/v1/stats/global/total_visits/
