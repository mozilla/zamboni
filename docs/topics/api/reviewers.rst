.. _reviewers:

=============
Reviewers API
=============

Reviewing
=========

.. note:: Requires authentication and permission to review apps.

.. http:get::  /api/reviewers/reviewing/

   Returns a list of apps that are being reviewed.

   **Request**:

   .. sourcecode:: http

      GET /api/reviewers/reviewing/ HTTP/1.1

   **Response**:

   .. sourcecode:: http

      {
        "meta": {
            "previous": None, ...
        },
        "objects': [
            {
                "resource_uri": "/api/apps/app/337141/"
            }
        ]
      }

   :statuscode 200: no error
