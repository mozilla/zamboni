import argparse
import json
import os
import urlparse

import requests
from requests_oauthlib import OAuth1


def main():
    parser = argparse.ArgumentParser(
        description='Reviewer onboarding data loader')
    parser.add_argument('url', type=str,
                        help='url of marketplace')
    parser.add_argument('apiKey', type=str,
                        help='api key to use')
    parser.add_argument('apiSecret', type=str,
                        help='api secret')
    args = parser.parse_args()
    oh = OAuth1(args.apiKey, client_secret=args.apiSecret,
                resource_owner_secret=None)
    client = requests.session()
    client.auth = oh
    client.headers = {'Content-Type': 'application/json'}

    appdir = os.path.join(os.path.dirname(__file__), 'reviewer_apps')
    apps = [json.load(open(os.path.join(appdir, appf)))
            for appf in os.listdir(appdir)
            if appf.endswith('.json')]

    def api_url(path):
        return urlparse.urljoin(args.url, '/api/v1/' + path + '/')

    def validate(url):
        response = client.post(api_url('apps/validation'),
                               data=json.dumps({'manifest': url}))
        if response.status_code == 201:
            return json.loads(response.content)['id']
        else:
            raise RuntimeError('Failed to submit app %s for validation: %s' % (
                url, response.status_code))

    validation_ids = [validate(app['manifest_url']) for app in apps]
    pending = set(validation_ids)
    while pending:
        for manifest_id in list(pending):
            response = client.get(api_url('apps/validation/'
                                          + str(manifest_id)))
            if response.status_code != 200:
                raise RuntimeError('Validation failure %s: %s' % (
                    manifest_id, response.status_code))
            else:
                content = json.loads(response.content)
                if content['processed']:
                    if content['valid']:
                        pending.remove(manifest_id)
                    else:
                        raise RuntimeError('Validation failed %s: %s' % (
                            manifest_id, content))

    appids = []

    def creat(validation_id):
        response = client.post(api_url('apps/app'),
                               data=json.dumps({'manifest': str(validation_id)}))
        content = json.loads(response.content)
        if response.status_code != 201:
            raise RuntimeError("Failed to create app %s: %s" % (
                validation_id, response.status_code))
        return content['id']
    appids = [creat(vid) for vid in validation_ids]

    for (app_id, app) in zip(appids, apps):
        response = client.put(
            api_url('apps/app/' + str(app_id)),
            data=json.dumps({
                'name': 'App %d' % (app_id,),
                'summary': 'App %d' % (app_id,),
                'categories': app['categories'],
                'support_email': 'app-reviewers@mozilla.org',
                'device_types': app['device_types'],
                'privacy_policy': app['privacy_policy'],
                'premium_type': 'free',
            }))
        if response.status_code != 202:
            raise RuntimeError("App update failed %s: %s" % (
                app_id, response.status_code))
        shotpath = os.path.join(appdir, "screenshot.png")
        shot = open(shotpath).read().encode('base64')
        client.post(api_url("apps/app/%s/preview" % app_id),
                    data=json.dumps({
                        'position': 0,
                        'file': {
                            'type': 'image/png',
                            'data': shot
                        }}))
        client.post(api_url("apps/app/%s/content_ratings" % app_id),
                    data=json.dumps({'submission_id': 0,
                                     'security_code': 0}))


main()
