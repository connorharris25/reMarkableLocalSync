# To-Do 
# Validate notebook names

import requests 
from pathlib import Path

# BACKUP_ALL_NOTEBOOKS 
# Recursively search through all folders and extract all notebooks
BACKUP_ALL_NOTEBOOKS = True

# OUTPUT_DIRECTORY
# Full path to the output folder. Copies the exact file structure on the tablet by default.
OUTPUT_DIRECTORY = Path("C:/temp")

# OUTPUT_FILE_FORMAT
# Options: pdf, rmdoc, both
OUTPUT_FILE_FORMAT = "both"

# TABLET_IP_ADDRESS
# Default IP is 10.11.99.1
TABLET_URL = "http://10.11.99.1"

# Outputs the main directory by default
def getCurrentDirectoryContents(directory: str = "") -> requests.Any:
    output = requests.get(TABLET_URL + "/documents/" + directory)
    output.raise_for_status()
    # To-Do
    # Implement error handling
    # Check inputs
    return output.json() # .JSON() is a list of directories

# Downloads the given notebook ID from the tablet.
def downloadNotebook(fileFormat: str = "rmdoc", notebookID: str = "", notebookName: str = "", outputDirectory: Path = OUTPUT_DIRECTORY) -> int:
    # To-Do
    # Implement error handling
    # Check inputs
    output = requests.get(TABLET_URL + "/download/" + notebookID + "/" + fileFormat)
    output.raise_for_status()

    outputFilePath: Path = outputDirectory
    outputFilePath /= notebookName
    outputFilePath = outputFilePath.with_suffix("." + fileFormat)

    with outputFilePath.open("wb") as file:
        file.write(output.content)

def main():
    toSearchID = [""]
    notebooks = []
    allItemsByID = {
        "" : {"VisibleName":"", "Parent":"", "ID":""}
    }

    def buildOutputDirectory(notebook: dict) -> Path:
        outputDirectory = OUTPUT_DIRECTORY
        toAppend = []

        currentID = notebook["ID"]
        currentItem = allItemsByID[currentID]

        while currentItem["Parent"] != "":
            toAppend.append(allItemsByID[currentItem["Parent"]]["VisibleName"])

            currentID = currentItem["Parent"]
            currentItem = allItemsByID[currentID]

        i = len(toAppend)
        while i > 0:
            outputDirectory /= toAppend[i - 1]
            i -= 1

        return outputDirectory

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
        outputDirectory = buildOutputDirectory(notebook)
        outputDirectory.mkdir(parents=True, exist_ok=True)

        try:
            if OUTPUT_FILE_FORMAT == "rmdoc" or OUTPUT_FILE_FORMAT == "both":
                downloadNotebook("rmdoc", notebook["ID"], notebook["VisibleName"], outputDirectory)
            if OUTPUT_FILE_FORMAT == "pdf" or OUTPUT_FILE_FORMAT == "both":
                downloadNotebook("pdf", notebook["ID"], notebook["VisibleName"], outputDirectory)

        except:
            print("[+] There was an issue extracting the notebook: " + notebook["VisibleName"])

if __name__ == "__main__":
    main()