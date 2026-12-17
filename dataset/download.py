#!/usr/bin/python3

import json
import os
import urllib.request
from tqdm import tqdm
import requests
import re

with open('flickr.json') as f:
    models = json.load(f)

text = requests.get('https://www.flickr.com/cameras').text
apiKey = re.search(r'\\"initialSiteKey\\":\\"([0-9a-f]{32})\\"', text).group(1)

URL = 'https://api.flickr.com/services/rest'

params = {
    'method': 'flickr.photos.getLargeSizes',
    'api_key': apiKey,
    'format': 'json',
    'nojsoncallback': 1,
    'hermes': 1,
}

for model in models:
    os.mkdir(model)
    print(f'{model=}')
    softwares = models[model]
    for software in softwares:
        softwareFolder = f'{model}/{software}'
        os.mkdir(softwareFolder)
        print(f'{software=}')
        users = softwares[software]
        for user in users:
            print(f'{user=}')
            userFolder = f'{softwareFolder}/{user}'
            os.mkdir(userFolder)
            photos = users[user]
            for photo in tqdm(photos):
                print(f'{photo=}')
                photoId = photo['photo id']
                params['photo_id'] = photoId
                data = requests.get(URL, params = params).json()
                for size in data['sizes']['size']:
                    if size['label'] == 'Original':
                        url = size['source']
                        filePath = f'{userFolder}/{photoId}.jpg'
                        urllib.request.urlretrieve(url, filePath)
                        break
