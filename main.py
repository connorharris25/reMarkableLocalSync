import requests 

# BACKUP_ALL_NOTEBOOKS 
# Recursively search through all folders and extract all notebooks
BACKUP_ALL_NOTEBOOKS = True

# OUTPUT_DIRECTORY
# Full path to the output folder. Copies the exact file structure on the tablet by default.
OUTPUT_DIRECTORY = "C:\\temp"

# OUTPUT_FILE_FORMAT
# Options: pdf, rmdoc, both
OUTPUT_FILE_FORMAT = "both"

# TABLET_IP_ADDRESS
# Default IP is 10.11.99.1
TABLET_URL = "http://10.11.99.1"

# Outputs the main directory by default
def getCurrentDirectory(directory = "") -> requests.Any:
    output = requests.get(TABLET_URL + "/documents/" + directory)
    output.raise_for_status()
    # To-Do
    # Implement error handling
    # Check inputs
    return output.json() # .JSON() is a list of directories

# Downloads the given notebook ID from the tablet.
def downloadNotebook(fileFormat = "rmdoc", notebookID = "", notebookName = "") -> int:
    # To-Do
    # Implement error handling
    # Check inputs
    output = requests.get(TABLET_URL + "/download/" + notebookID + "/" + fileFormat)
    output.raise_for_status()

    with open(OUTPUT_DIRECTORY + "\\" + notebookName + "." + fileFormat, "wb") as file:
        file.write(output.content)


# To-Do
# Track the directory structure, and mimic that structure on the output directory.
# Currently, it keeps all notebooks in the same directory without preserving the structure.
def main():
    toSearch = ["/documents/"]
    toExtract = []

    while toSearch:
        currentSearchID = toSearch.pop()
        currentDirectoryContents = getCurrentDirectory(currentSearchID)
        
        for item in currentDirectoryContents:
            if item["Type"] == "CollectionType": # Folder
                toSearch.append(item["ID"])
            elif item["Type"] == "DocumentType": # Notebook
                toExtract.append(item)

    for notebook in toExtract:
        try:
            if OUTPUT_FILE_FORMAT == "rmdoc" or OUTPUT_FILE_FORMAT == "both":
                downloadNotebook("rmdoc", notebook["ID"], notebook["VisibleName"])
            if OUTPUT_FILE_FORMAT == "pdf" or OUTPUT_FILE_FORMAT == "both":
                downloadNotebook("pdf", notebook["ID"], notebook["VisibleName"])
        except:
            print("[+] There was an issue extracting the notebook: " + notebook["VisibleName"])

if __name__ == "__main__":
    main()