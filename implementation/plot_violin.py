import matplotlib.pyplot as plt
import random
import matplotlib as mpl
import matplotlib
import seaborn as sns
from matplotlib.scale import LogScale, SymmetricalLogScale, LinearScale
import numpy as np

METRIC = r'$\Delta$sPCE'#'sPCE'#'Pearson'#'ΔsPCE'#'ICsPCE'#
SHOW_USERS = False
HIDE_FLICKR = False#True

FPR_THRESHOLDS = {
    'sPCE': {
        'Google Pixel 10 Pro XL': 2_051,
        'Google Pixel 10 Pro': 2_652,
        'Samsung Galaxy S25 Ultra\nSoftware\nS938BXXS7BYLR': 1_117,
        'Samsung Galaxy S25 Ultra\nSoftware\nS938USQSBCZF5': 1_802,
        'Samsung Galaxy S25 Ultra\nSoftware\nS938USQS8BZBB': 719,
        'Apple iPhone 17 Pro Max\niOS 26.2': 314,
        'Apple iPhone 17 Pro Max\niOS 26.1': 1_527,
        'Apple iPhone 17 Pro Max\niOS 26.0.1': 213,
    },
    r'$\Delta$sPCE': {
        'Google Pixel 10 Pro XL': 483,
        'Google Pixel 10 Pro': 908,
        'Samsung Galaxy S25 Ultra\nSoftware\nS938BXXS7BYLR': 440,
        'Samsung Galaxy S25 Ultra\nSoftware\nS938USQSBCZF5': 828,
        'Samsung Galaxy S25 Ultra\nSoftware\nS938USQS8BZBB': 68,
        'Apple iPhone 17 Pro Max\niOS 26.2': 30,
        'Apple iPhone 17 Pro Max\niOS 26.1': 59,
        'Apple iPhone 17 Pro Max\niOS 26.0.1': 9,
    }
}

IS_FLICKR_WILD = False
if IS_FLICKR_WILD:
    FPR_THRESHOLDS = {
        'sPCE': {
            'Google Pixel 10 Pro XL': 3_395,
            'Samsung Galaxy S25 Ultra': 1_771,
            'Apple iPhone 17 Pro Max': 1_839,
        },
        r'$\Delta$sPCE': {
            'Google Pixel 10 Pro XL': 921,
            'Samsung Galaxy S25 Ultra': 540,
            'Apple iPhone 17 Pro Max': 1_372,
        },
    }

r'''
FPR_THRESHOLDS = {
    'sPCE': {
        'Google Pixel 10 Pro XL': 4_462,
        'Samsung Galaxy S25 Ultra': 1_979,
        'Apple iPhone 17 Pro Max': 854,
    },
    r'$\Delta$sPCE': {
        'Google Pixel 10 Pro XL': 1_727,
        'Samsung Galaxy S25 Ultra': 1_091,
        'Apple iPhone 17 Pro Max': 154,
    },
}
'''

##

#LinearScale()
SCALE = SymmetricalLogScale()# if METRIC != 'Pearson' else LinearScale()#LogScale() if METRIC == 'sPCE' else SymmetricalLogScale()
TR = SCALE.get_transform()
#INV = TR.inverted().transformr'$\Delta$sPCE'

NEED_SMALLER_FONT = not SHOW_USERS

mpl.rcParams['figure.dpi'] = 150

FACTOR = 0.15
plt.subplots_adjust(top = 0.880 - FACTOR, bottom = 0.110 + FACTOR)

FACTOR = 0.5
META_FACTOR = 40

xTicks = []
xTicksLabels = []

lastBrand = None
brandShift = 0

if NEED_SMALLER_FONT:
    plt.rcParams.update({
        'text.usetex': True,
    })

sectionXStart = -FACTOR - META_FACTOR // 2
sectionTitles = [
    'Apple iPhone 14 Pro',

    'Google Pixel 10',
    SAMSUNG_GALAXY_S25_ULTRA,
    APPLE_IPHONE_17_PRO_MAX,
]
if SHOW_USERS:
    sectionTitles = MODELS#[MODELS[0].splitlines()[0]]
sectionIndex = 0
PLACEHOLDER = '.' if NEED_SMALLER_FONT else ''
LATEX_NEWLINE = r'\\'#`\newline`

def addOrReplaceTick(newTick, newLabel):
    global xTicks, xTicksLabels
    for tickIndex, tick in enumerate(xTicks):
        if tick == newTick:
            xTicksLabels[tickIndex] =  xTicksLabels[tickIndex].replace('.', newLabel, 1)
            break
    else:
        xTicks += [newTick]
        xTicksLabels += [newLabel]

LABEL_FACTOR = 2

dataMin, dataMax = None, None

for modelIndex, model in enumerate(MODELS):
    print(f'{model=}')
    initialModel = model
    if METRIC in ['sPCE', 'Pearson']:
        sameInstanceCorrelations = sameInstanceCorrelationsByModel.get(model, [])
        differentInstancesCorrelations = differentInstancesCorrelationsByModel.get(model, [])
    else:
        sameInstanceCorrelations = sameInstanceICsPCEByModel.get(model, [])
        differentInstancesCorrelations = differentInstancesICsPCEByModel.get(model, [])

    '''
    sameInstanceCorrelations = sPCEDifferencesByModel.get(model, [])
    differentInstancesCorrelations = list(map(lambda sameInstanceCorrelation: -sameInstanceCorrelation, sameInstanceCorrelations))
    actualDifferentInstancesCorrelations = actualDifferentInstancesCorrelationsByModel.get(model, [])
    '''
    print(f'{len(sameInstanceCorrelations)=}')

    brand = model.split(' ')[0]
    if lastBrand is not None and brand != lastBrand:
        brandShift += META_FACTOR // 2
        newSectionXStart = modelXShift + META_FACTOR // 2
        plt.axvline(newSectionXStart, color = 'black')
        middleX = (sectionXStart + newSectionXStart) / 2
        sectionTitle = sectionTitles[sectionIndex]
        addOrReplaceTick(middleX, sectionTitle)
        sectionXStart = newSectionXStart
        sectionIndex += 1
    lastBrand = brand
    model = ' '.join(model.split(' ')[1:])
    modelLines = model.splitlines()
    if model != '':
        if modelLines[0] == ' '.join(SAMSUNG_GALAXY_S25_ULTRA.split()[1:]):
            # ['I'] + modelLines[1:-1]
            model = '\n'.join(modelLines[:-1] + [rf'\scriptsize{{{modelLines[-1]}}}' if NEED_SMALLER_FONT else modelLines[-1]])
        modelLines = model.splitlines()
        modelLines[0] = PLACEHOLDER
        #modelLines = modelLines[1:]
        if SHOW_USERS and HIDE_FLICKR:
            modelLines[-1] = f'Instance {modelIndex + 1}'
    model = '\n'.join(modelLines)
    #model = model.replace('\n', LATEX_NEWLINE)
    #model = rf'\textbf{{{model}}}'
    if not SHOW_USERS:
        GOOGLE_SOFTWARE_VERSION = 'HDR+ 1.0.888945374zd'
        match modelIndex:
            case 0:
                model = f'{PLACEHOLDER}\nPro XL\n\\tiny{{{GOOGLE_SOFTWARE_VERSION}}}'#{LATEX_NEWLINE}#r
                #model = 'Pro XL'
            case 1:
                model = f'{PLACEHOLDER}\nPro\n\\tiny{{{GOOGLE_SOFTWARE_VERSION}}}'#LATEX_NEWLINE#r
                #model = 'Pro'
    #model = rf'\begin{{center}}{{{model}}}\end{{center}}'
    #model = rf'{PLACEHOLDER}\begin{{center}}{{{model}}}\end{{center}}'
        model = f'{PLACEHOLDER}\niOS 16.2'

    modelXShift = modelIndex * META_FACTOR // 2 + brandShift
    print(f'{modelXShift=}')

    '''
    for color, correlations, label in (('green', sameInstanceCorrelations, 'the same user'), ('red', differentInstancesCorrelations, 'different users')):#[::-1]:
    #for distributionIndex, (color, correlations, label) in enumerate((('green', sameInstanceCorrelations, 'the same user'), ('red', differentInstancesCorrelations, 'the same user (wrong order)'), ('orange', actualDifferentInstancesCorrelations, 'different users'))):
        print(f'{len(correlations)=}'),
        labelShift = 1 if label == 'the same user' else -1
        #LABEL_FACTOR = 3
        #labelShift = distributionIndex - 1
        labelShift *= LABEL_FACTOR
        for correlationIndex, correlation in enumerate(correlations):
            x = random.random() - FACTOR
            x += labelShift
            x += modelXShift
            arguments = [x, correlation]
            namedArguments = {
                'facecolors': 'none',
                'edgecolors': color,
                #'alpha': 0.5,
            }
            if modelIndex == 0 and correlationIndex == 0:
                label = METRIC if METRIC != 'sPCE' else f'sPCE between a test image and an estimated PRNU of {label}'#Correlation
                namedArguments['label'] = label
            plt.scatter(*arguments, **namedArguments)
            '''
        #break
    # `['a']`
    hue = ['matching'] * len(sameInstanceCorrelations) + ['mismatching'] * len(differentInstancesCorrelations)
    # * 100 does not help.
    #print(f'{min(differentInstancesCorrelations)=}')
    #print(f'{min(sameInstanceCorrelations)=}')
    data = {
        'x': [modelXShift] * (len(sameInstanceCorrelations) + len(differentInstancesCorrelations)),
        'data': (sameInstanceCorrelations + differentInstancesCorrelations),
        'hue': hue,
        #'palette': {0: "green", 1: "red"},#['green', 'red'],
    }
    actualData = data['data']
    if False:
        dataModelMin = min(actualData)
        dataMin = dataModelMin if dataMin is None else min(dataMin, dataModelMin)

        dataModelMax = max(actualData)
        dataMax = dataModelMax if dataMax is None else max(dataMax, dataModelMax)
    data['data'] = TR.transform(actualData)
    #sns.violinplot(data = data, x = 'x', y = 'data', split = True, hue = 'hue')
    sns.violinplot(data = data, x = 'x', y = 'data', cut = 0, width = 3 * META_FACTOR / 8, split = True, hue = 'hue', native_scale = True, palette = ['green', 'red'], alpha = 0.75, bw_adjust=0.375, legend = 'auto' if modelIndex == 0 else False)#, inner_kws={'marker': 'o'})#, inner = None)#, log_scale = [False, True])#, bw_adjust=0.5)#, inner = None) #bw_adjust=0.04)
    #[modelXShift] * len(data['data'])
    #sns.boxplot(data, x = 'x', y = 'data', fliersize=30, native_scale = True, width = 3 * META_FACTOR / 8)
    #data['data']
    #
    #data['data'] = TR.inverted().transform(data['data'])
    #sns.boxplot(data, x = 'x', y = 'data', native_scale = True, showbox = False, whiskerprops = {'visible': False}, medianprops = {'visible': False}, meanprops = {'visible': False}, capprops = {'visible': False}, log_scale = [False, True])#boxprops = {'visible': False}, ), kwargs = {'showbox': False})#, linecolor = 'red')#True#[False, True])
    #continue
    # widths = 3 * META_FACTOR / 8
    # * len(data['data'])
    # data['data']
    #plt.boxplot(sameInstanceCorrelations + differentInstancesCorrelations, positions = [modelXShift], showbox = True, showcaps = True)#, showfliers = True)#, flierprops=dict(marker="o", markerfacecolor="red", markersize=30))
    width = 5 * 2
    #for distributionIndex, (distribution, color) in enumerate([(sameInstanceCorrelations, 'green'), (differentInstancesCorrelations, 'red')]):
    # lightgreen
    '''
    for distribution, epsilon, color in [(sameInstanceCorrelations, -1, 'green'), (differentInstancesCorrelations, 1, 'red')]:
        #  + epsilon * width
        parts = plt.violinplot(distribution, [modelXShift], widths = width, facecolor = color, linecolor = color, points = 100)#, showextrema = False)# 'black', showextrema = True, showmedians = True)#showmeans = True,
        for body in parts['bodies'] + [parts['cmaxes'], parts['cmins']]:
            otherSide = epsilon * np.inf
            m = np.mean(body.get_paths()[0].vertices[:, 0])
            body.get_paths()[0].vertices[:, 0] = np.clip(body.get_paths()[0].vertices[:, 0], otherSide if epsilon == -1 else m, m if epsilon == -1 else otherSide)
    '''
    #plt.violinplot(sameInstanceCorrelations, [modelXShift - width], widths = width, facecolor = 'green', linecolor = 'green')
    #plt.violinplot(differentInstancesCorrelations, [modelXShift + width], widths = width, facecolor = 'red', linecolor = 'red')
    #plt.axhline(10, -0.1, 0.1)
    if not SHOW_USERS:
        H_LINE_FACTOR = 7.5
        # 0
        #plt.hlines(TR.transform(FPR_THRESHOLDS[METRIC][initialModel]), modelXShift - H_LINE_FACTOR, modelXShift + H_LINE_FACTOR, color = 'blue', label = r'5 \% FPR' if modelIndex == 0 else None)#color = 'salmon')#'lightblue')#I am not satisfied of default cyan
    xTicks += [modelXShift]
    xTicksLabels += [model]#f'\n{model}']
    #break

newSectionXStart = modelXShift + META_FACTOR // 2

middleX = (sectionXStart + newSectionXStart) / 2
sectionTitle = sectionTitles[sectionIndex]
addOrReplaceTick(middleX, sectionTitle)

SHOW_LITERATURE_SPCE = False
LITERATURE_SPCE = 60
if SHOW_LITERATURE_SPCE:
    plt.axhline(TR.transform(LITERATURE_SPCE), label = 'Literature sPCE threshold', linestyle = 'dashed')

if NEED_SMALLER_FONT:
    def getLaTeXLabel(label):
        label = label.replace('\n', LATEX_NEWLINE)
        label = rf'\begin{{center}}{{{label}}}\end{{center}}'
        return label

    xTicksLabels = list(map(getLaTeXLabel, xTicksLabels))

locs, labels = plt.xticks(xTicks, xTicksLabels)

'''
for loc in locs:
    loc.set_visible(False)
'''
#labels[0].set_text('Test')
#locs[0].get_text()
'''
locs[0].label1.set_text('A')
locs[0].label2.set_text('B')
'''

#plt.gca().axes.get_xaxis().get_major_ticks()[0].tick2line.set_markersize(0)

#plt.axhline(0, linestyle = 'dotted')
#plt.axhline(50, linestyle = 'dotted')

plt.ylabel(METRIC)
if True:#False:#METRIC != 'Pearson':
    Y_SCALE = {
        'sPCE': 'log',
        r'$\Delta$sPCE': 'symlog',
        'Pearson': 'linear',
    }[METRIC]#'symlog' if METRIC not in ['sPCE', 'Pearson'] else 'log'#'linear'

    #plt.yscale(Y_SCALE)
    # 0

    def getTicks(bound):
        return np.logspace(0, bound, bound + 1)

    ticks = plt.yticks()[0]
    print(f'{ticks=}')
    ticks = TR.inverted().transform(ticks)

    # Should determine below and above power of 10 from existing ticks instead, well it may lead in unnecessary extreme ticks and debatable to take closer to 0 tick as may miss values or remove vertical space
    #  if not SHOW_USERS else 6
    #ticks = (list(-getTicks(6)) if METRIC != 'sPCE' else []) + (([0] if METRIC != 'sPCE' else []) + list(getTicks(6)))[2 if SHOW_USERS else 0:]#[-1_000_000, -100_000, -10_000, -1_000, -100, -10, -1, 0, 1, 10, 100, 1_000, 10_000, 100_000, 1_000_000]

    def getMatplotlibTicks(subs):
        global ticks
        l = matplotlib.ticker.SymmetricalLogLocator(base = 10, linthresh = 2, subs = subs)# if METRIC != 'sPCE' else matplotlib.ticker.LogLocator(base = 10, subs = subs)
        l.create_dummy_axis()
        #ticks = sorted(l.tick_values(min(ticks), max(ticks)))
        #l = SCALE
        if dataMin is not None:
            ticks = sorted(l.tick_values(dataMin, dataMax))
        print(f'{max(ticks)=}')
        return ticks

    ticks = getMatplotlibTicks([1])

    if SHOW_LITERATURE_SPCE:
        ticks += [LITERATURE_SPCE]

    #ticks = plt.yticks()[0]#ax.get_yticks()
    #ax.set_yticks(ticks)
    #ax.set_yticklabels([f'{v:g}' for v in INV(ticks)])
    #ticks = [1, 10, 100, 1000]
    #ticks = [-100, -10, -1, 1, 10, 100, 1_000]
    #plt.yticks(TR.transform(ticks), [f'{v:,.0f}'.replace(',', ' ') for v in (ticks)])
    plt.yticks(TR.transform(ticks), [f'{v:,.0f}'.replace(',', ' ') for v in (ticks)])#INV

    '''
    ticks = getMatplotlibTicks(numpy.arange(0, 1, 0.1))

    plt.yticks(TR.transform(ticks), minor = True)
    '''

#plt.xlim(-FACTOR * META_FACTOR, FACTOR * META_FACTOR)
plt.xlim(-FACTOR * META_FACTOR, FACTOR * META_FACTOR * len(MODELS) + brandShift)

#plt.yticks(list(plt.yticks()[0]) + [50])

#if METRIC == 'sPCE':
#plt.gca().yaxis.set_major_formatter(plt.matplotlib.ticker.FuncFormatter(lambda x, pos: f'{(x):,.0f}'.replace(',', ' ')))#INV

#plt.legend(loc = 'upper right')
plt.legend(loc = 'upper center', bbox_to_anchor=(0.5, -0.15 if SHOW_USERS else -0.18))
#plt.legend([],[], frameon=False)
plt.xlabel('')

plt.grid(alpha = 0.3, which = 'both')

xaxis = plt.gca().axes.get_xaxis()
xticks = xaxis.get_major_ticks()

for xtick, gridLine in zip(xticks, xaxis.get_gridlines()):
    if r'\\' not in xtick.label2.get_text():#r'{.\\' not in xtick.label1.get_text():
        xtick.tick1line.set_visible(False)#.set_markersize(0)
        gridLine.set_visible(False)
        #print(xtick.label2.get_text())
    else:
        xtick.label2.set_text('Test')

plt.show()
