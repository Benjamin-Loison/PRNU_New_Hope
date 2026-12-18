# sPCE computation

```diff
 def main(inputs, areInputsEstimatedPrnus, outputs, denoiser, combiningNoiseResiduals, postProcessing, correlation, isVerbose):
     estimatedPrnus = []
-    for input_, isInputAnEstimatedPrnu, output in zip(inputs, areInputsEstimatedPrnus, outputs):
-        estimatedPrnus += [singleCameraInstance(input_, isInputAnEstimatedPrnu, output, denoiser, combiningNoiseResiduals, postProcessing, isVerbose)]
+    for inputIndex, (input_, isInputAnEstimatedPrnu, output) in enumerate(zip(inputs, areInputsEstimatedPrnus, outputs)):
+        estimatedPrnu = singleCameraInstance(input_, isInputAnEstimatedPrnu, output, denoiser, combiningNoiseResiduals, postProcessing, isVerbose)
+        otherInputIndex = 1 - inputIndex
+        # Need basic averaging operator to work as wanted for the moment
+        if isInputAnEstimatedPrnu and not areInputsEstimatedPrnus[otherInputIndex]:# and combiningNoiseResiduals is CombiningNoiseResiduals.MAXIMUM_LIKELIHOOD_ESTIMATOR:
+            # Have to load image file, can't leverage other `estimatedPrnu` as it is noise residual
+            otherInput = inputs[otherInputIndex]
+            otherInputImage = mainGetNotRawImage(open(otherInput, 'rb'), fileName = otherInput, isVerbose = True)
+            otherInputImage = getLargestCommonCrop(otherInputImage, estimatedPrnu)
+            estimatedPrnu = getLargestCommonCrop(estimatedPrnu, otherInputImage)
+            estimatedPrnu *= otherInputImage
+        estimatedPrnus += [estimatedPrnu]
+    for estimatePrnuIndex in range(2):
+        estimatedPrnus[estimatePrnuIndex] = getLargestCommonCrop(estimatedPrnus[estimatePrnuIndex], estimatedPrnus[1 - estimatePrnuIndex])
```

In `users/`:

## Split into training and testing sets

```bash
NUMBER_OF_PHOTOS_BY_SET=20
RESOLUTION_REGEX=', ([0-9]{3,})x([0-9]{3,})'
for user in *@*
do
    echo $user
    cd $user/
    mkdir all/
    mv *.jpg all/
    photos=$(ls all/ | shuf --random-source=<(yes 0))
    mkdir -p sets/{training,testing}/
    ABSOLUTE_FOLDER=${PWD}/all
    for photo in $photos
    do
        fileOutput=$(file all/$photo)
        if [[ "$fileOutput" =~ $RESOLUTION_REGEX ]]
        then
            height=${BASH_REMATCH[1]}
            width=${BASH_REMATCH[2]}
            if [ $height -gt $width ]
            then
                echo $photo
                ln -s $ABSOLUTE_FOLDER/$photo sets/training/$photo
            fi
        else
            echo 'Resolution regex does not match!'
            exit 1
        fi
    done | head -n $NUMBER_OF_PHOTOS_BY_SET > /dev/null
    # Necessary
    echo "$photos" | tail -n $NUMBER_OF_PHOTOS_BY_SET | xargs -I % ln -s $ABSOLUTE_FOLDER/% sets/testing/%
    cd ../
done
```

## Make resolution portrait

```bash
RESOLUTION_REGEX='([0-9]{3,})x([0-9]{3,})'
for user in *@*
do
	echo $user
	cd $user/sets/testing/
	for file in *.jpg
	do
		echo "|$file|"
		fileOutput=$(file --dereference $file)
		if [[ "$fileOutput" =~ $RESOLUTION_REGEX ]]
		then
			if [ ${BASH_REMATCH[1]} -lt ${BASH_REMATCH[2]} ]
			then
				jpegtran -rotate 90 $file | sponge $file
				echo 'Rotating'
			fi
		else
			echo 'Resolution regex does not match!'
			exit 1
		fi
	done
	cd -
done
```

## Generate other possible rotation

```bash
for user in *@*
do
    cd $user/sets/testing/
    for file in *.jpg
    do
        photoId=$(basename $file .jpg)
        notRotatedFileName=${photoId}_0.jpg
        mv $file $notRotatedFileName
        rotatedFileName=${photoId}_180.jpg
        time jpegtran -rotate 180 -outfile $rotatedFileName $notRotatedFileName
    done
    cd -
done
```

## Estimate reference PRNUs

```bash
FOLDER=logs/training
mkdir -p $FOLDER/
PRNU_EXTRACTION=~/prnu_extraction/main.py
sed -i -E 's/(SAVE_ESTIMATED_PRNU = )False/\1True/' $PRNU_EXTRACTION
for user in *@*
do
    echo $user
    (
        cd $user/
        unbuffer $PRNU_EXTRACTION --input_0 sets/training/ --input_1 /dev/null --combining-noise-residuals maximum_likelihood_estimator --post-processing zero_mean --output_0 training_green_mle_zero_mean_estimated_prnu --verbose
    ) &> $FOLDER/$user.txt &
done
```

## Computes test correlations

```bash
COMMON_FOLDER=$PWD
FILE_EXTENSION=jpg
PRNU_EXTRACTION=~/prnu_extraction/main.py
sed -i -E 's/(SAVE_ESTIMATED_PRNU = )True/\1False/' $PRNU_EXTRACTION
for referenceUser in *@*
do
    for testUser in *@*
    do
        testingFolder=$PWD/logs/testing/$referenceUser/$testUser
        mkdir -p $testingFolder/
        (
            cd $referenceUser/
            intermediaryFolder=$testUser/sets/testing
            for testFile in $COMMON_FOLDER/$intermediaryFolder/*.$FILE_EXTENSION
            do
                logFilePath=$testingFolder/$(basename $testFile .jpg).txt
                if [ ! -f $logFilePath ]
                then
                    (
                        time unbuffer $PRNU_EXTRACTION --input_0 training_green_mle_zero_mean_estimated_prnu.npy --is-input-0-an-estimated-prnu True --input_1 $testFile --post-processing zero_mean --correlation spce --verbose
                    ) &> $logFilePath
                fi
            done
        ) &
    done
done
```
