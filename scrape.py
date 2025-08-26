#!/usr/bin/env python3

import datetime
import json
import requests
import sys
import time


# token: https://readwise.io/access_token
token = '<REPLACE_WITH_YOUR_TOKEN>'


def check_auth_validity():
    response = requests.get(
        url="https://readwise.io/api/v2/auth/",
        headers={"Authorization": f"Token {token}"}
    )
    return response.status_code == 204


def fetch_reader_document_list_api(updated_after=None, location=None):
    full_data = []
    next_page_cursor = None
    while True:
        params = {}
        if next_page_cursor:
            params['pageCursor'] = next_page_cursor
        if updated_after:
            params['updatedAfter'] = updated_after
        if location:
            params['location'] = location
        print("Making export api request with params " + str(params) + "...")
        response = requests.get(
            url="https://readwise.io/api/v3/list/",
            params=params,
            headers={"Authorization": f"Token {token}"}
        )

        if response.status_code == 429:
            print("Got a rate limit; sleeping for 70 seconds")
            time.sleep(70)
            continue

        if response.status_code >= 200 and response.status_code < 300:
            full_data.extend(response.json()['results'])
            next_page_cursor = response.json().get('nextPageCursor')
            if not next_page_cursor:
                break
        else:
            response.raise_for_status()

    return full_data


def get_all_time():
    # Get all of a user's documents from all time
    all_data = fetch_reader_document_list_api()
    with open('all_data.json', 'w') as f:
        json.dump(all_data, f)


def get_archived():
    # Get all of a user's archived documents
    archived_data = fetch_reader_document_list_api(location='archive')
    with open('archive.json', 'w') as f:
        json.dump(archived_data, f)


def get_after():
    # if you want to get new documents updated after some date, do this:
    docs_after_date = datetime.datetime.now() - datetime.timedelta(days=1)  # use your own stored date
    new_data = fetch_reader_document_list_api(docs_after_date.isoformat())
    with open('new_data.json', 'w') as f:
        json.dump(new_data, f)


if __name__ == '__main__':
    if not check_auth_validity():
        print("Invalid token")
        sys.exit(1)

    get_all_time()
