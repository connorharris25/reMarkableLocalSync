# To-Do 
# Validate notebook names

import requests 
from pathlib import Path
import pathvalidate

# BACKUP_ALL_NOTEBOOKS 
# Recursively search through all folders and extract all notebooks
BACKUP_ALL_NOTEBOOKS = True

# PARENT_DIRECTORY
# Full path to the parent output folder. All disk writes will occur inside this directory.
PARENT_DIRECTORY = Path("C:/temp")

# OUTPUT_FILE_FORMAT
# Options: pdf, rmdoc, both
OUTPUT_FILE_FORMAT = "both"

# TABLET_IP_ADDRESS
# Default IP is 10.11.99.1
TABLET_URL = "http://10.11.99.1"

def sanitizeFileName(fileName: str) -> str:
    if not pathvalidate.is_valid_filename(fileName, platform="universal"):
        print(f"Sanitizing file name from \"{fileName}\"", end="")
        fileName = pathvalidate.sanitize_filename(fileName, platform="universal")
        print(f" to \"{fileName}\"")

    return fileName

# Outputs the main directory by default
def getCurrentDirectoryContents(directory: str = "") -> list[dict]:
    output = requests.get(TABLET_URL + "/documents/" + directory)
    output.raise_for_status()
    # To-Do
    # Implement error handling
    # Check inputs
    return output.json() # .JSON() is a list of directories

# Downloads the given notebook ID from the tablet.
def downloadNotebook(fileFormat: str = "rmdoc", notebookID: str = "", notebookName: str = "", outputDirectory: Path = PARENT_DIRECTORY) -> None:
    # To-Do
    # Implement error handling
    # Check inputs
    output = requests.get(TABLET_URL + "/download/" + notebookID + "/" + fileFormat)
    output.raise_for_status()

    notebookName = sanitizeFileName(notebookName)

    outputFilePath: Path = outputDirectory
    outputFilePath /= notebookName
    outputFilePath = outputFilePath.with_suffix("." + fileFormat)

    # To-Do 
    # Check if file exists, prompt for overwrite 
    with outputFilePath.open("wb") as file:
        file.write(output.content)
        file.close()

    print(f"Successfully exported notebook \"{notebookName}\" to folder \"{outputDirectory}\" as \"{fileFormat}\"")

def buildOutputDirectory(notebook: dict, allItemsByID: dict[dict]) -> Path:
    outputDirectory = PARENT_DIRECTORY
    toAppend = []

    currentID = notebook["ID"]
    currentItem = allItemsByID[currentID]

    while currentItem["Parent"] != "":
        toAppend.append(allItemsByID[currentItem["Parent"]]["VisibleName"])

        currentID = currentItem["Parent"]
        currentItem = allItemsByID[currentID]

    i = len(toAppend)
    while i > 0:
        toAppend[i - 1] = sanitizeFileName(toAppend[i - 1])
        outputDirectory /= toAppend[i - 1]
        i -= 1

    return outputDirectory

# Will validate a directory name
def validateDirectory(directory: Path) -> Path:
    if not pathvalidate.is_valid_filepath(directory, platform="universal"):
        print(f"Sanitizing directory from \"{directory}\"", end="")
        directory = pathvalidate.sanitize_filepath(directory, platform="universal")
        print(f" to \"{directory}\"")

    return directory

def main():
    toSearchID = [""]
    notebooks = []
    allItemsByID = {
        "" : {"VisibleName":"", "Parent":"", "ID":""}
    }

    #########################################
    # End Function and Variable Definitions #
    #########################################

    while toSearchID:
        currentSearchID = toSearchID.pop()
        currentDirectoryContents = getCurrentDirectoryContents(currentSearchID)
        for item in currentDirectoryContents:
            allItemsByID[item["ID"]] = item
            if item["Type"] == "CollectionType": # Folder
                toSearchID.append(item["ID"])
            elif item["Type"] == "DocumentType": # Notebook
                notebooks.append(item)

    for notebook in notebooks:
        print("")

        outputDirectory = buildOutputDirectory(notebook, allItemsByID)
        outputDirectory = validateDirectory(outputDirectory)
        outputDirectory.mkdir(parents=True, exist_ok=True)

        if OUTPUT_FILE_FORMAT == "rmdoc" or OUTPUT_FILE_FORMAT == "both":
            downloadNotebook("rmdoc", notebook["ID"], notebook["VisibleName"], outputDirectory)
        if OUTPUT_FILE_FORMAT == "pdf" or OUTPUT_FILE_FORMAT == "both":
            downloadNotebook("pdf", notebook["ID"], notebook["VisibleName"], outputDirectory)


if __name__ == "__main__":
    main()