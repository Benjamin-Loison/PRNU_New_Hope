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

##

def resetVariables():
    global sameInstanceCorrelations, differentInstancesCorrelations, sPCEDifferences, sameInstanceCorrelationByPhotoId, differentInstancesCorrelationsByPhotoId, allCorrelations, allICSPCE
    sameInstanceCorrelations = []
    differentInstancesCorrelations = []

    sPCEDifferences = []

    sameInstanceCorrelationByPhotoId = {}
    differentInstancesCorrelationsByPhotoId = {}

    allCorrelations = {}
    allICSPCE = {}

#resetVariables()

METRIC = 'sPCE'#'Pearson'

LINE_REGEX = re.compile(rf'{METRIC}: (-?\d+.\d+(?:e-\d{{2}})?)')
FILE_EXTENSION = 'txt'
FILE_REGEX = re.compile(rf'([\d ]+)_(0|180)\.{FILE_EXTENSION}')

## This cell can be run by metadata profile

def getCorrelationsFromContent(content):
    lines = content.splitlines()
    correlations = []
    for line in lines:
        if lineMatch := LINE_REGEX.fullmatch(line):
            correlation = float(lineMatch.group(1))
            correlations += [correlation]
    return correlations

def getCorrelationFromContent(content):
    lines = content.splitlines()
    for line in lines:
        if lineMatch := LINE_REGEX.fullmatch(line):
            correlation = float(lineMatch.group(1))
            return correlation

def fillsPCEVariables():
    # Is `global` `userSameInstanceCorrelation` really necessary? I doubt so.
    global sameInstanceCorrelations, sameInstanceCorrelationByPhotoId, differentInstancesCorrelations, userSameInstanceCorrelation, sPCEDifferences, differentInstancesCorrelationsByPhotoId, allCorrelations
    initialWorkingDirectory = os.getcwd()

    users = os.listdir()

    #for user in [1, 7]:
    #    users.remove(str(user))

    '''
    if MODEL == SAMSUNG_GALAXY_S25_PLUS:
        users.remove('142839480@N05')
    elif MODEL == APPLE_IPHONE_17_PRO_MAX:
        users.remove('195460786@N06')
    '''
    '''
    sameInstanceCorrelations = []
    differentInstancesCorrelations = []

    sPCEDifferences = []
    '''

    for referenceUser in users:
        allCorrelations[referenceUser] = {}
        referenceUserSameInstanceCorrelations = []
        #print(f'{referenceUser=}')
        usersCopy = users.copy()
        usersCopy.remove(referenceUser)
        photoIds = []#set()
        for testUser in [referenceUser] + usersCopy:
            #print(f'{testUser=}')
            allCorrelations[referenceUser][testUser] = []
            isSameInstance = referenceUser == testUser
            #os.chdir(f'{referenceUser}/{testUser}')
            os.chdir(f'{testUser}/{referenceUser}')
            if photoIds == []:
                for possibleCorrelationFile in os.listdir():
                    #print(f'{possibleCorrelationFile=}')
                    possibleCorrelationFileMatch = FILE_REGEX.fullmatch(possibleCorrelationFile)
                    # do not use `int` for leading `0` for Apple iPhone 14 Pro CSAFE
                    photoId = (possibleCorrelationFileMatch.group(1))
                    # Due to rotation. What do I mean?
                    if photoId not in photoIds:
                        photoIds += [photoId]
            #print(f'{len(photoIds)=}')
            #print(f'{photoIds=}')
            for photoIdIndex, photoId in enumerate(photoIds):
                correlationNotFound = False
                correlations = []
                for rotation in [0, 180]:
                    photoRotationFilePath = f'{photoId}_{rotation}.{FILE_EXTENSION}'
                    with open(photoRotationFilePath) as f:
                        content = f.read()
                        #lines = content.splitlines()
                    correlation = getCorrelationFromContent(content)
                    '''
                    for line in lines:
                        if lineMatch := LINE_REGEX.fullmatch(line):
                            correlation = float(lineMatch.group(1))
                            correlations += [correlation]
                            break
                    '''
                    if correlation is not None:
                        correlations += [correlation]

                    else:
                        print(f'{referenceUser=}')
                        print(f'{testUser=}')
                        print(f'{photoRotationFilePath=}')
                        print('Correlation not found!')
                        correlationNotFound = True
                        #continue
                        #exit(1)
                        #raise Exception
                #else:
                #    continue
                if correlationNotFound:
                    continue
                #operator = min if isSameInstance else max
                operator = max
                correlation = operator(correlations)
                #if referenceUser not in allCorrelations:
                allCorrelations[referenceUser][testUser] += [correlation]
                modelPhotoIds = photoIdsByModel[MODEL]
                #print('before {len(modelPhotoIds)=}')
                modelPhotoIds.add(photoId)
                #print(f'after {len(modelPhotoIds)=}')
                photoIdsByModel[MODEL] = modelPhotoIds
                #print(f'{correlation=}')
                if isSameInstance:
                    sameInstanceCorrelations += [correlation]
                    referenceUserSameInstanceCorrelations += [correlation]
                    sameInstanceCorrelationByPhotoId[photoId] = correlation
                else:
                    #if not photoIdIndex in referenceUserSameInstanceCorrelations:
                    #    continue
                    differentInstancesCorrelations += [correlation]
                    userSameInstanceCorrelation = referenceUserSameInstanceCorrelations[photoIdIndex]
                    sPCEDifferences += [userSameInstanceCorrelation - correlation]
                    differentInstancesCorrelationsByPhotoId[photoId] = differentInstancesCorrelationsByPhotoId.get(photoId, []) + [correlation]
            '''
            sameInstanceCorrelation = sameInstanceCorrelations[-1]
            print(f'{sameInstanceCorrelation=}')
            differentInstancesCorrelationsExcerpt = differentInstancesCorrelations[-len(usersCopy):]
            print(f'{differentInstancesCorrelationsExcerpt=}')
            print(f'{sPCEDifferences[-len(usersCopy):]=}')
            for differentInstancesCorrelationsExcerptElement in differentInstancesCorrelationsExcerpt:
                if differentInstancesCorrelationsExcerptElement > sameInstanceCorrelation:
                    raise Exception()
            '''
            os.chdir(initialWorkingDirectory)
            #break

#fillsPCEVariables()

'''
referenceUserModel = MODEL + f'\n{os.getcwd().split("/")[-1].split("_")[0]}'#f'\n{referenceUser}'
MODELS += [referenceUserModel]
sameInstanceCorrelationsByModel[referenceUserModel] = sameInstanceCorrelations
differentInstancesCorrelationsByModel[referenceUserModel] = differentInstancesCorrelations
sPCEDifferencesByModel[referenceUserModel] = sPCEDifferences
'''

##

#sameInstanceCorrelationsMin = min(sameInstanceCorrelations)
print(f'{len(sameInstanceCorrelations)=}')
print(f'{len(differentInstancesCorrelations)=}')
print(f'{len(sPCEDifferences)=}')

def fillModelsPCEVariables():
    sameInstanceCorrelationsByModel[MODEL] = sameInstanceCorrelations
    differentInstancesCorrelationsByModel[MODEL] = differentInstancesCorrelations
    sPCEDifferencesByModel[MODEL] = sPCEDifferences
    allCorrelationsByModel[MODEL] = allCorrelations

#fillModelsPCEVariables()

##

import itertools

differentInstancesCorrelationsTmp = []
for photoDifferentInstancesCorrelations in differentInstancesCorrelationsByPhotoId.values():
    photoPairsOfDifferentInstancesCorrelations = itertools.combinations(photoDifferentInstancesCorrelations, 2)
    for photoPairOfDifferentInstancesCorrelations in photoPairsOfDifferentInstancesCorrelations:
        for order in [0, 1]:
            differentInstancesCorrelationsTmp += [photoPairOfDifferentInstancesCorrelations[1 - order] - photoPairOfDifferentInstancesCorrelations[order]]

#differentInstancesCorrelations = differentInstancesCorrelationsTmp
actualDifferentInstancesCorrelationsByModel[MODEL] = differentInstancesCorrelationsTmp

##

"""
#WANTED_FALSE_POSITIVE_RATE = 10 ** (-1)
SPCE_DIFFERENCE_THRESHOLD = 10 ** 9

isPositive = lambda sPCEDifference: sPCEDifference > 0

positives = len(list(filter(isPositive, sPCEDifferences)))
negatives = len(list(filter(lambda sPCEDifference: not isPositive(sPCEDifference), sPCEDifferences)))

truePositives = positives
falsePositives = negatives
#falseNegatives = 0

CLASS_THRESHOLD = 0

for sPCEDifference in sorted(sPCEDifferences):
    truePositiveRate = truePositives / positives
    falsePositiveRate = falsePositives / negatives
    print(f'{truePositiveRate=}')
    print(f'{falsePositiveRate=}')
    '''
    if sPCEDifference > SPCE_DIFFERENCE_THRESHOLD:
        if sPCEDifference > CLASS_THRESHOLD:
            # Predict positive
            # TP stays TP
            pass
        else:
            # Predict negative
            # TP becomes FN
            print('TP becomes FN')
            truePositives -= 1
            #falseNegatives += 1
    else:
        if sPCEDifference > CLASS_THRESHOLD:
            # Predict positive
            print('FP becomes TN')
            # FP becomes TN
            # We don't track TN
            falsePositives -= 1
        else:
            # Predict negative
            # TN stays TN
            pass
    '''
    if sPCEDifference > 0:#SPCE_DIFFERENCE_THRESHOLD:
        truePositives -= 1
    else:
        falsePositives -= 1


    truePositiveRate = truePositives / positives
    falsePositiveRate = falsePositives / negatives
    print(f'{truePositiveRate=}')
    print(f'{falsePositiveRate=}')
    #if sPCEDifference > 0:
    #    break
"""

from enum import Enum, auto
from decimal import Decimal

class Correlation(Enum):
    INTRA_CLASS = auto()
    INTER_CLASS = auto()

#brands = set([model.split()[0] for model in MODELS])
variantsByBrand = {}
for model in MODELS:
    #print(f'{model=}')
    brand = model.split()[0]#''
    variant = model#' '.join(model.split(' ')[1:])
    variantsByBrand[brand] = variantsByBrand.get(brand, []) + [variant]

numberOfBrands = len(variantsByBrand)
print(f'{numberOfBrands=}')
maximumNumberOfVariantsByBrand = max(map(len, variantsByBrand.values()))
print(f'{maximumNumberOfVariantsByBrand=}')
#numberOfBrands = 1
fig, axs = plt.subplots(numberOfBrands, maximumNumberOfVariantsByBrand)#1 if IS_FLICKR_WILD else maximumNumberOfVariantsByBrand
#print(f'{axs[0]=}')
ax = axs
axs = [axs] if IS_FLICKR_WILD else [[axs]]

METRICS = [
    ('sPCE', 'blue'),
    #('Pearson', 'blue'),
    #('sPCE difference', 'green'),
    (r'$\Delta$sPCE', 'green'),
]

# [The Stack Overflow answer 58065394](https://stackoverflow.com/a/58065394)
#def my_ceil(a, precision = 0):
#    return np.true_divide(np.ceil(a * 10**precision), 10**precision)

import math

def ceil_scientific(x):
    if x == 0:
        return 0

    exponent = math.floor(math.log10(x))
    scale = 10 ** exponent

    return math.ceil(x / scale * 10) / 10 * scale

LATEX = True
PLOT = False

if LATEX:
    METRICS = METRICS[::-1]

def ROCCurve(metrics = None):
    global correlationSteps, falsePositiveRates, truePositiveRates
    totalNumberOfInterCorrelations = 0

    #variantsByBrand = {'Samsung': ['Samsung Galaxy S25 Ultra\nSoftware\nS938USQSBCZF5']}

    truePositiveRateAtLowestFalsePositiveRates = {}#[]

    for brandIndex, (brand, variants) in enumerate(variantsByBrand.items()):
        if PLOT:
            print(f'{brand=}')
        for variantIndex, variant in enumerate(variants):
            if PLOT:
                print(f'{variant=}')
            sPCEDifferences = sPCEDifferencesByModel.get(variant, [])
            sameInstanceICsPCE = sameInstanceCorrelationsByModel.get(variant, [])
            differentInstancesICsPCE = differentInstancesCorrelationsByModel.get(variant, [])
            actualDifferentInstancesICsPCE = actualDifferentInstancesCorrelationsByModel.get(variant, [])
            # Just for empty check.
            #sPCEDifferences = sameInstanceICsPCE
            '''
            print(f'{sameInstanceICsPCE=}')
            print(f'{differentInstancesICsPCE=}')
            '''

            ax = axs[brandIndex]
            if not IS_FLICKR_WILD:
                ax = ax[variantIndex]
            #for metricIndex, metric in enumerate(['sPCE', 'sPCE difference']):
            auc_cs = []
            lines = []
            for metricIndex, (metric, color) in enumerate(METRICS):
                if metrics is not None and metric not in metrics:
                    continue
                if not LATEX:
                    print(f'{metric=}')
                truePositiveRates = [1]
                falsePositiveRates = [1]

                #if sPCEDifferences != []:
                #print('before')
                if sameInstanceICsPCE != []:
                    #print(f'{metric=}')
                    match metric:
                        case r'$\Delta$sPCE':#'sPCE difference':
                            #print('b')
                            intrasPCEDifferences = sameInstanceICsPCEByModel.get(variant, [])#sPCEDifferences#[]
                            intersPCEDifferences = differentInstancesICsPCEByModel.get(variant, [])#list(map(lambda sPCEDifference: -sPCEDifference, sPCEDifferences))# + actualDifferentInstancesICsPCE#[]

                            intraCorrelations = intrasPCEDifferences
                            interCorrelations = intersPCEDifferences

                        case _:#'sPCE'
                            #print('a')
                            intraCorrelations = sameInstanceICsPCE
                            interCorrelations = differentInstancesICsPCE

                    # For sanity check
                    #interCorrelations += [max(intraCorrelations) * 2]
                    #del interCorrelations[-1]

                    correlations = [(intraCorrelation, Correlation.INTRA_CLASS) for intraCorrelation in intraCorrelations] + [(interCorrelation, Correlation.INTER_CLASS) for interCorrelation in interCorrelations]
                    correlations.sort(key = lambda tup: tup[0])

                    if metric == 'sPCE':
                        #print(f'{len(interCorrelations)=}')
                        totalNumberOfInterCorrelations += len(interCorrelations)
                    truePositive = len(intraCorrelations)
                    falsePositive = len(interCorrelations)
                    if metricIndex == 0:
                        #print(f'{"%.2E" % Decimal(1 / (truePositive + falsePositive))=}')
                        #print(f'{"%.1E" % Decimal(my_ceil(1 / (truePositive + falsePositive), 1))=}')
                        #fprLessThan = '%.1E' % Decimal(ceil_scientific(1 / (truePositive + falsePositive)))
                        fprLessThan = '%.1E' % Decimal(ceil_scientific(1 / falsePositive))
                        components = fprLessThan.split('E')
                        #print(f'{fprLessThan.replace("E", " * 10^{") + "}"=}')
                        #print(f'${components[0]} * 10^{{{int(components[1])}}}$', end = ' & ')

                    auc_c = 0
                    correlationSteps = {}
                    for correlation, correlationClass in correlations:
                        correlationStep = correlationSteps.get(correlation, {Correlation.INTRA_CLASS: 0, Correlation.INTER_CLASS: 0})
                        correlationStep[correlationClass] += 1
                        correlationSteps[correlation] = correlationStep

                    # verify keys being sorted
                    #numberOfCorrelations = 0
                    first = True
                    falsePositiveRatePrecision = 0.05#1 / len(interCorrelations)#1 / len(intraCorrelations + interCorrelations)
                    truePositiveRateAtLowestFalsePositiveRate = None
                    lastTruePositiveRate = 1
                    lastFalsePositiveRate = 1
                    for correlationIndex, (correlationKey, correlationClasses) in enumerate(sorted(correlationSteps.items())):
                        # TP becomes FN
                        truePositive -= correlationClasses[Correlation.INTRA_CLASS]
                        # FP becomes TN
                        falsePositive -= correlationClasses[Correlation.INTER_CLASS]

                        truePositiveRate = truePositive / len(intraCorrelations)
                        falsePositiveRate = falsePositive / len(interCorrelations)
                        '''
                        if correlationIndex >= 60:#in [60, 61, 62]:
                            print(f'{correlationIndex=}')
                            print(f'{correlationKey=}')
                            print(f'{truePositiveRate=}')
                            print(f'{falsePositiveRate=}')
                            print(f'{correlationClasses=}')
                            print()
                        '''
                        '''
                        for class_ in [Correlation.INTRA_CLASS, Correlation.INTER_CLASS]:
                            numberOfCorrelations += len(correlationClasses[class_])
                        '''
                        if falsePositiveRate <= falsePositiveRatePrecision and first:
                            if not LATEX:
                                print(f'{correlationIndex=} {len(correlationSteps)=}')
                                print(f'{correlationKey=}')
                                print(f'{truePositiveRate=}')
                                if metricIndex == 1:
                                    print(f'{truePositiveRate - metricTruePositiveRate}')
                                    #raise Exception
                                else:
                                    metricTruePositiveRate = truePositiveRate
                                print(f'{falsePositiveRate=}')
                            truePositiveRateAtLowestFalsePositiveRate = truePositiveRate
                            #if metricIndex == 1:
                                #truePositiveRateAtLowestFalsePositiveRates += [truePositiveRateAtLowestFalsePositiveRate]
                            truePositiveRateAtLowestFalsePositiveRates[metric] = truePositiveRateAtLowestFalsePositiveRates.get(metric, []) + [truePositiveRateAtLowestFalsePositiveRate]
                            first = False
                            roundedCorrelation = (f'{round(correlationKey):,}'  if correlationKey != np.float64('inf') else 'inf').replace(',', ' ').replace(' ', '~')
                            # f'{round(correlationKey) if correlationKey != np.float64("inf") else "inf":,}'
                            if PLOT:
                                print(f'{round(truePositiveRate * 100, 1)} & {roundedCorrelation}', end = ' & ' if metricIndex == 0 else '\n')

                        truePositiveRates += [truePositiveRate]
                        falsePositiveRates += [falsePositiveRate]
                        falsePositiveRateDifference = lastFalsePositiveRate - falsePositiveRate
                        auc_c += ((truePositiveRate + lastTruePositiveRate) / 2) * falsePositiveRateDifference
                        lastTruePositiveRate = truePositiveRate
                        lastFalsePositiveRate = falsePositiveRate

                #

                if brand == 'Google':
                    #(HDR+ 1.0.888945374zd)
                    actualVariant = 'Pro XL Software HDR+ 1.0.888945374zd' if variantIndex == 0 else 'Pro'
                else:
                    actualVariant = ' '.join(variant.splitlines()[1:]).replace('Software', 'OS')
                if len(sPCEDifferences) == 0:#sPCEDifferences == []:
                    auc_c = None
                if len(sPCEDifferences) != 0 and PLOT:#sPCEDifferences != []:
                    label = f'{metric} (AUC: {round(auc_c, 3)})'#round(auc_c, 3)#f'AUC: {round(auc_c, 3)}'#'ROC curve'
                    #print(f'{len(falsePositiveRates)=}')
                    line = ax.plot(falsePositiveRates, truePositiveRates, label = label, color = color)
                    lines += line

                    #plt.axvline(falsePositiveRatePrecision, color = 'red', linestyle = 'dashed')
                    #plt.vlines(falsePositiveRatePrecision, 0, truePositiveRateAtLowestFalsePositiveRate, color = 'red', linestyle = 'dashed')
                    x = falsePositiveRatePrecision#0
                    ax.scatter(x, truePositiveRateAtLowestFalsePositiveRate, color = color)
                    # `loc` necessary in some cases
                    ax.legend(loc = 'lower right')
                    #ax.legend(title = 'AUC')

                if not LATEX:
                    print(f'{auc_c=}')
                    print()
                auc_cs += [auc_c]
            if PLOT:
                ax.set_title(actualVariant)#\n

                ax.set_xlabel('False positive rate')
                ax.set_ylabel('True positive rate')
                if variantIndex == 0:
                    if brand == 'Google':
                        rowTitle = 'Google Pixel 10'
                    else:
                        rowTitle = ''#variant.splitlines()[0]
                    ax.set_ylabel(f'{rowTitle}\n\n{ax.get_ylabel()}')#brand)
                SCALE = 'log'#'symlog'
                #plt.xscale(SCALE)
                #raise Exception
        if PLOT:
            for nextVariantIndex in range(variantIndex + 1, maximumNumberOfVariantsByBrand):
                axs[brandIndex][nextVariantIndex].set_visible(False)
            print()

    #fig.legend(lines, list(map(lambda metric: f'{metric[0]} (AUC)', METRICS)), loc = 'lower center')

    #plt.tight_layout()

    if PLOT:
        print(f'{totalNumberOfInterCorrelations=}')

        plt.show()

#ROCCurve()

##

DELTA_SPCE_TPR = [
    77.5,
    60.0,
    44.0,
    63.3,
    70.0,
    90.0,
    93.8,
    77.5,
]

DELTA_SPCE_TPR = map(lambda x: x / 100, DELTA_SPCE_TPR)

'''
differences = []
for truePositiveRateAtLowestFalsePositiveRate, deltaSPCETPR in zip(truePositiveRateAtLowestFalsePositiveRates, DELTA_SPCE_TPR):
    differences += [truePositiveRateAtLowestFalsePositiveRate * 100 - deltaSPCETPR]
'''

def getDifferences(firstElements, secondElements):
    differences = []
    for firstElement, secondElement in zip(firstElements, secondElements):
        if firstElement != 0:
            differences += [round(firstElement - secondElement, 2)]
        #else:
    return differences

differences = getDifferences(truePositiveRateAtLowestFalsePositiveRates[r'$\Delta$sPCE'], truePositiveRateAtLowestFalsePositiveRates['Pearson'])

print('Tested metric - Pearson:\n')

print(f'{differences=}')
print(f'{np.mean(differences)=}')#

differences = getDifferences(truePositiveRateAtLowestFalsePositiveRates[r'$\Delta$sPCE'], DELTA_SPCE_TPR)

print()

print('Tested metric - article delta sPCE:\n')

print(f'{differences=}')
print(f'{np.mean(differences)=}')#sum

##

import numpy as np

wrongGuess = 0

for photoId in sameInstanceCorrelationByPhotoId:
    photoSameInstanceCorrelation = sameInstanceCorrelationByPhotoId[photoId]
    photoDifferentInstancesCorrelations = differentInstancesCorrelationsByPhotoId[photoId]
    print(f'{photoSameInstanceCorrelation=}')
    print(f'{photoDifferentInstancesCorrelations=}')
    ICsPCE = photoSameInstanceCorrelation / np.mean(photoDifferentInstancesCorrelations)
    print(f'{ICsPCE=}')
    '''
    for photoDifferentInstancesCorrelation in photoDifferentInstancesCorrelations:
        if photoDifferentInstancesCorrelation > photoSameInstanceCorrelation:
            raise Exception()
    '''
    if ICsPCE < 1:
        wrongGuess += 1
        print('WRONG')
        #raise Exception()
    print()

print(f'{len(sameInstanceCorrelationByPhotoId)=}')
print(f'{wrongGuess / len(sameInstanceCorrelationByPhotoId)=}')

##

sameInstanceCorrelationByPhotoId =
differentInstancesCorrelationsByPhotoId

##

import numpy as np

sameInstanceICsPCEByModel = {}
differentInstancesICsPCEByModel = {}

##

def fillICsPCEVariables():
    global sameInstanceDeltaSPCEByPhotoId, differentInstancesDeltaSPCEByPhotoId

    sameInstanceICsPCE = []
    differentInstancesICsPCE = []

    #sameInstanceDeltaSPCEByPhotoId = {}
    #differentInstancesDeltaSPCEByPhotoId = {}

    for photoId in sameInstanceCorrelationByPhotoId:
        photoCorrelations = [sameInstanceCorrelationByPhotoId[photoId]] + differentInstancesCorrelationsByPhotoId[photoId]
        photoDifferentInstancesDeltaSPCE = []
        for photoCorrelationIndex in range(len(photoCorrelations)):
            photoSameInstanceCorrelation = photoCorrelations[photoCorrelationIndex]
            photoDifferentInstancesCorrelations = photoCorrelations[:photoCorrelationIndex] + photoCorrelations[photoCorrelationIndex + 1:]
            #print(f'{len(photoDifferentInstancesCorrelations)=}')
            #ICsPCE = photoSameInstanceCorrelation / np.mean(photoDifferentInstancesCorrelations)
            #ICsPCE = photoSameInstanceCorrelation / np.median(photoDifferentInstancesCorrelations)
            print(f'{np.std(photoDifferentInstancesCorrelations)=}')
            '''
            if np.std(photoDifferentInstancesCorrelations) == 0:
                ICsPCE = 0
            else:
            '''
            #ICsPCE = np.mean(photoDifferentInstancesCorrelations)
            ICsPCE = (photoSameInstanceCorrelation - np.mean(photoDifferentInstancesCorrelations))
            #ICsPCE = (photoSameInstanceCorrelation - np.median(photoDifferentInstancesCorrelations))
            #ICsPCE = (photoSameInstanceCorrelation - np.mean(photoDifferentInstancesCorrelations)) / np.std(photoDifferentInstancesCorrelations)

            if photoCorrelationIndex == 0:
                sameInstanceICsPCE += [ICsPCE]
                sameInstanceDeltaSPCEByPhotoId[photoId] = ICsPCE
            else:
                '''
                if ICsPCE > 2:
                    print(f'{photoSameInstanceCorrelation=} {photoDifferentInstancesCorrelations=}')
                '''
                differentInstancesICsPCE += [ICsPCE]
                photoDifferentInstancesDeltaSPCE += [ICsPCE]
        differentInstancesDeltaSPCEByPhotoId[photoId] = photoDifferentInstancesDeltaSPCE

    print(f'{len(sameInstanceICsPCE)=}')
    sameInstanceICsPCEByModel[MODEL] = sameInstanceICsPCE
    print(f'{len(differentInstancesICsPCE)=}')
    differentInstancesICsPCEByModel[MODEL] = differentInstancesICsPCE

    # No need to by per model, as already identify by a photo ID which is specific to a model
    #sameInstanceDeltaSPCEByPhotoIdByModel[MODEL] = sameInstanceDeltaSPCEByPhotoId
    #differentInstancesDeltaSPCEByPhotoIdByModel[MODEL] = differentInstancesDeltaSPCEByPhotoId

#fillICsPCEVariables()

##

sameInstanceCorrelationsByModel[MODEL] = sameInstanceICsPCE
differentInstancesCorrelationsByModel[MODEL] = differentInstancesICsPCE

## For aging iOS version

# Apple\n
MODEL = 'iPhone XS Max'
MODELS = [MODEL]

# Source?
content = pyperclip.paste()
correlations = getCorrelationsFromContent(content)

##

sameInstanceCorrelationsByModel[MODEL] = correlations

## Update manually `correlations`

differentInstancesCorrelationsByModel[MODEL] = correlations

sPCEDifferences = np.array(sameInstanceCorrelationsByModel[MODEL]) - np.array(differentInstancesCorrelationsByModel[MODEL])

sPCEDifferencesByModel[MODEL] = sPCEDifferences

sameInstanceICsPCEByModel[MODEL] = sPCEDifferences
differentInstancesICsPCEByModel[MODEL] = list(map(lambda sPCEDifference: -sPCEDifference, sPCEDifferences))

##

sameInstanceCorrelationsByModel = {}
differentInstancesCorrelationsByModel = {}
sPCEDifferencesByModel = {}
actualDifferentInstancesCorrelationsByModel = {}
allCorrelationsByModel = {}

photoIdsByModel = {model: set() for model in MODELS}
sameInstanceDeltaSPCEByPhotoId = {}
differentInstancesDeltaSPCEByPhotoId = {}

##

MODELS = [
    'Google Pixel 10 Pro XL',
    'Samsung Galaxy S25 Ultra\nSoftware\nS938BXXS7BYLR',
    'Apple iPhone 17 Pro Max\niOS 26.2',
]

##

HOME = os.environ['HOME']
METADATA_PROFILE_ZERO_MEAN = False
IS_FLICKR_WILD = False

#os.chdir(f'{HOME}/guess_model/testing/')

for MODEL in MODELS:
    print(f'{MODEL=}')
    #continue
    '''
    if IS_FLICKR_WILD:
        newCwd = f'{HOME}/flickr_wild/spces/'
    else:
        newCwd = f'{HOME}/logs/{"" if METADATA_PROFILE_ZERO_MEAN else "no_"}metadata_profile_zero_mean/'
        #newCwd = f'{HOME}/pearson/'
        #newCwd = f'{HOME}/flickr_no_later_processing/logs/'
        #newCwd = f'{HOME}/guess_model/testing/'
    os.chdir(newCwd)
    '''
    modelLines = MODEL.replace(' ', '_').splitlines()
    modelFolder = modelLines[0].lower()

    #if IS_FLICKR_WILD:
    newCwd = modelFolder
    '''
    else:
        if MODEL.startswith('Google'):
            newCwd = f'google_pixel_10/{modelFolder}'
            #newCwd = f'google_pixel_10_pro_xl/{modelFolder}'
        else:
            newCwd = f'{modelFolder}/{"_".join(modelLines[1:])}'
    '''
    #newCwd = f'{modelFolder}_natural_ultra'
    newCwd = f'{modelFolder}_blank_natural_wide'
    os.chdir(newCwd)

    resetVariables()
    fillsPCEVariables()
    fillModelsPCEVariables()
    fillICsPCEVariables()
    #break
