#!/usr/bin/env python3

import json
import os
from tqdm import tqdm
import requests
import re

# Changing `IMPERSONATE` (or first half of IPv4) helps avoiding HTTP code 429
# Possible values: `None`, `''`, `'firefox'`, `'chrome'`, `'edge'`, `'safari'` and `'tor'`
IMPERSONATE = None
if IMPERSONATE is not None:
    import curl_cffi

    session = curl_cffi.Session(impersonate = IMPERSONATE)
else:
    session = requests.Session()

with open('flickr.json') as f:
    models = json.load(f)

text = requests.get('https://www.flickr.com/cameras').text
apiKey = re.search(r'\\"initialSiteKey\\":\\"([0-9a-f]{32})\\"', text).group(1)

URL = 'https://api.flickr.com/services/rest'

params = {
    'method': 'flickr.photos.getInfo',
    'api_key': apiKey,
    'format': 'json',
    'nojsoncallback': 1
}

COOKIES = {
    'fmvt': '',
}

LARGE_SIZES_TOKEN = 'large_sizes_token'

def createFolder(folder):
    os.makedirs(folder, exist_ok = True)

# If face 429, then consider above `IMPERSONATE`.
def download(url, filePath):
    response = session.get(url)
    content = response.content

    with open(filePath, 'wb') as f:
        f.write(content)

for model in models:
    createFolder(model)
    print(f'{model=}')
    softwares = models[model]
    for software in softwares:
        softwareFolder = f'{model}/{software}'
        createFolder(softwareFolder)
        print(f'{software=}')
        users = softwares[software]
        for user in users:
            print(f'{user=}')
            userFolder = f'{softwareFolder}/{user}'
            createFolder(userFolder)
            photos = users[user]
            for photo in tqdm(photos):
                print(f'{photo=}')
                photoId = photo['photo id']
                filePath = f'{userFolder}/{photoId}.jpg'
                if not os.path.isfile(filePath):
                    params['photo_id'] = photoId
                    data = requests.get(URL, params = params, cookies = COOKIES).json()
                    additionalParams = {
                        'method': 'flickr.photos.getLargeSizes',
                        LARGE_SIZES_TOKEN: data['photo'][LARGE_SIZES_TOKEN],
                    }
                    data = session.get(URL, params = params | additionalParams, cookies = COOKIES).json()
                    for size in data['sizes']['size']:
                        url = size['source']
                        if size['label'] == 'Original':
                            download(url, filePath)
                            break
                    else:
                        print('Original size not found!')
                        # Below code allows downloading same resolution but lower quality version
                        #download(url, filePath)