# EEG Data — BCI Competition IV 2a

Place locally downloaded BCI Competition IV dataset 2a recordings in this directory to run the offline EEG pipeline. The frontend reads the processed A03 export in `frontend/public/data/`.

## Download

Open the competition's download section and select **data set 2a**. Extract `A03T.gdf` into this directory to reproduce the training session used in the thesis. [BCI Competition IV downloads](https://www.bbci.de/competition/iv/#download)

## Expected files

| File       | Description                    |
|------------|--------------------------------|
| A01T.gdf   | Subject 1, Training session    |
| A01E.gdf   | Subject 1, Evaluation session  |
| A02T.gdf   | Subject 2, Training session    |
| ...        | ...                            |
| A09T.gdf   | Subject 9, Training session    |
| A09E.gdf   | Subject 9, Evaluation session  |

## Configuration

Set the subject and session in `backend/.env`:

```
EEG_DATA_DIR=./data/eeg
EEG_SUBJECT=A03
EEG_SESSION=T
```

If no GDF files are found, the pipeline generates synthetic demo data.
