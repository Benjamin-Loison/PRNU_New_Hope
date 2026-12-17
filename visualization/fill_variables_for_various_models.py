import pyperclip
import re
import os

GOOGLE_PIXEL_10_PRO_XL = 'Google Pixel 10 Pro XL'
GOOGLE_PIXEL_10_PRO = 'Google Pixel 10 Pro'
SAMSUNG_GALAXY_S25_ULTRA = 'Samsung Galaxy S25 Ultra'
APPLE_IPHONE_17_PRO_MAX = 'Apple iPhone 17 Pro Max'

MODELS = [GOOGLE_PIXEL_10_PRO]
MODEL = GOOGLE_PIXEL_10_PRO

MODELS = [GOOGLE_PIXEL_10_PRO_XL, GOOGLE_PIXEL_10_PRO, SAMSUNG_GALAXY_S25_ULTRA, APPLE_IPHONE_17_PRO_MAX]

MODEL = GOOGLE_PIXEL_10_PRO_XL
MODEL = f'{APPLE_IPHONE_17_PRO_MAX}\niOS 26.1'
MODEL = f'{SAMSUNG_GALAXY_S25_ULTRA}\nSoftware\nS938USQSBCZF5'
MODEL = ''

DEFAULT_FIELD = 'Software'
def getModels(model, variants, field = DEFAULT_FIELD):
    return [f'{model}\n{field}' + (' ' if field != DEFAULT_FIELD else '\n') + variant for variant in variants]
    
# [f'iOS {iOS}' for iOS in ['26.2', '26.1', '26.0.1']]
MODELS = [GOOGLE_PIXEL_10_PRO_XL, GOOGLE_PIXEL_10_PRO] + getModels(SAMSUNG_GALAXY_S25_ULTRA, ['S938BXXS7BYLR', 'S938USQSBCZF5', 'S938USQS8BZBB']) + getModels(APPLE_IPHONE_17_PRO_MAX, ['26.2', '26.1', '26.0.1'], 'iOS') 
MODELS = [GOOGLE_PIXEL_10_PRO_XL, SAMSUNG_GALAXY_S25_ULTRA, APPLE_IPHONE_17_PRO_MAX]

sameInstanceCorrelations = []
differentInstancesCorrelations = []

sPCEDifferences = []

LINE_REGEX = re.compile(r'sPCE: (-?\d+.\d+(?:e-\d{2})?)')
FILE_EXTENSION = 'txt'
FILE_REGEX = re.compile(rf'(\d+)_(0|180)\.{FILE_EXTENSION}')

## This cell can be run by metadata profile

initialWorkingDirectory = os.getcwd()

users = os.listdir()

MODEL_BY_USER = True

for referenceUser in users:
    if MODEL_BY_USER:
        sameInstanceCorrelations = []
        differentInstancesCorrelations = []

        sPCEDifferences = []

    referenceUserSameInstanceCorrelations = []
    #print(f'{referenceUser=}')
    usersCopy = users.copy()
    usersCopy.remove(referenceUser)
    photoIds = []#set()
    for testUser in [referenceUser] + usersCopy:
        #print(f'{testUser=}')
        isSameInstance = referenceUser == testUser
        #os.chdir(f'{referenceUser}/{testUser}')
        os.chdir(f'{testUser}/{referenceUser}')
        if photoIds == []:
            for possibleCorrelationFile in os.listdir():
                possibleCorrelationFileMatch = FILE_REGEX.fullmatch(possibleCorrelationFile)
                photoId = int(possibleCorrelationFileMatch.group(1))
                # Due to rotation. What do I mean?
                if photoId not in photoIds:
                    photoIds += [photoId]
        #print(f'{len(photoIds)=}')
        for photoIdIndex, photoId in enumerate(photoIds):
            correlations = []
            for rotation in [0, 180]:
                photoRotationFilePath = f'{photoId}_{rotation}.{FILE_EXTENSION}'
                with open(photoRotationFilePath) as f:
                    lines = f.read().splitlines()
                for line in lines:
                    if lineMatch := LINE_REGEX.fullmatch(line):
                        correlation = float(lineMatch.group(1))
                        correlations += [correlation]
                        break
                else:
                    print(f'{referenceUser=}')
                    print(f'{testUser=}')
                    print(f'{photoRotationFilePath=}')
                    print('Correlation not found!')
                    exit(1)
            #operator = min if isSameInstance else max
            operator = max
            correlation = operator(correlations)
            #print(f'{correlation=}')
            if isSameInstance:
                sameInstanceCorrelations += [correlation]
                referenceUserSameInstanceCorrelations += [correlation]
            else:
                differentInstancesCorrelations += [correlation]
                userSameInstanceCorrelation = referenceUserSameInstanceCorrelations[photoIdIndex]
                sPCEDifferences += [userSameInstanceCorrelation - correlation]
        os.chdir(initialWorkingDirectory)
    #break
    if MODEL_BY_USER:
        referenceUserModel = referenceUser#MODEL + f'\n{referenceUser}'
        MODELS += [referenceUserModel]
        sameInstanceCorrelationsByModel[referenceUserModel] = sameInstanceCorrelations
        differentInstancesCorrelationsByModel[referenceUserModel] = differentInstancesCorrelations
        sPCEDifferencesByModel[referenceUserModel] = sPCEDifferences

##

#sameInstanceCorrelationsMin = min(sameInstanceCorrelations)
print(f'{len(sameInstanceCorrelations)=}')
print(f'{len(differentInstancesCorrelations)=}')
print(f'{len(sPCEDifferences)=}')

sameInstanceCorrelationsByModel[MODEL] = sameInstanceCorrelations
differentInstancesCorrelationsByModel[MODEL] = differentInstancesCorrelations
sPCEDifferencesByModel[MODEL] = sPCEDifferences
