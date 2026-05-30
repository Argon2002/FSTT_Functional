import os
import shutil
import re
import subprocess

source_dir = r"C:\Users\mhmah\OneDrive\Desktop\University\FSTT\Final_Assignments\Functional_Assignment\maven_selenium_project_Petclinic"
parent_dir = r"C:\Users\mhmah\OneDrive\Desktop\University\FSTT\Final_Assignments\Functional_Assignment"

t1_dir = os.path.join(parent_dir, "Petclinic_T1_NoComments")
t2_dir = os.path.join(parent_dir, "Petclinic_T2_WithComments")
t3_dir = os.path.join(parent_dir, "Petclinic_T3_WithWebPages")
temp_html_runner = os.path.join(parent_dir, "Temp_HTML_Runner")

placeholder = "// Insert here a JUnit 5 assertion\n        // that correctly reflects the purpose of the test."

comments_dict = {
    "TestAddOwnerWithEmptyAddress": "Check that the error message 'must not be blank' is displayed under the address field.",
    "TestAddOwnerWithEmptyCity": "Check that the error message 'must not be blank' is displayed under the city field.",
    "TestAddOwnerWithEmptyFirstName": "Check that the error message 'must not be blank' is displayed under the first name field.",
    "TestAddOwnerWithEmptyLastName": "Check that the error message 'must not be blank' is displayed under the last name field.",
    "TestAddOwnerWithEmptyTelephone": "Check that the error message related to an empty telephone is displayed correctly.",
    "TestAddOwnerWithLongTelephone": "Check that the error message 'Telephone must be a 10-digit number' is displayed for the telephone field.",
    "TestAddOwnerWithNotNumericTelephone": "Check that the error message 'Telephone must be a 10-digit number' is displayed when the telephone contains characters.",
    "TestAddOwnerWithValidData": "Check that the newly added owner's first name, last name, address, city, and telephone appear correctly in the owner details list.",
    "TestEditOwnerEmptyField": "Check that the error message 'must not be blank' is displayed when owner field(s) is edited and left empty.",
    "TestEditOwnerWithLongTelephone": "Check that the error message 'Telephone must be a 10-digit number' is displayed when the edited telephone is too long.",
    "TestEditOwnerWithNotNumericTelephone": "Check that the error message 'Telephone must be a 10-digit number' is displayed when the edited telephone contains non-numeric characters.",
    "TestEditOwnerWithValidData": "Check that the owner's modified name is correctly displayed in the owner details result after saving the edit.",
    "TestFindAllOwner": "Check that the 'owners' table element is present on the page when searching for all owners.",
    "TestFindExistingOwner": "Check that the specific existing owner's name is found and displayed on the results table page.",
    "TestFindExistingOwnerFromAll": "Check that 'George Franklin' is found inside the table of all owners.",
    "TestFindNotExistingOwner": "Check that the error message 'has not been found' is displayed when searching for a non-existent owner.",
    "TestPetToOwner": "Check that the new pet is successfully added and its accurate pet name appears in the owner's pet list.",
    "TestPetToOwnerWithEmptyField": "Check that exactly two inline error messages are displayed when trying to add a new pet with empty required fields."
}

def ignore_files(dir, files):
    return [f for f in files if f in ('target', '.git', '.vscode', '.idea', 'maven-status')]

def recreate_dir(path):
    if os.path.exists(path):
        shutil.rmtree(path)
    shutil.copytree(source_dir, path, ignore=ignore_files)

# 1. & 2. Create T1 and T2
print("Creating Treatment 1 and Treatment 2...")
recreate_dir(t1_dir)
recreate_dir(t2_dir)

regex_pattern = r"(assertTrue|assertEquals|fail)\s*\([^;]+;"

for t_dir, is_t2 in [(t1_dir, False), (t2_dir, True)]:
    test_path = os.path.join(t_dir, "src", "test", "java", "com", "example")
    for root, _, files in os.walk(test_path):
        for file in files:
            if file.endswith(".java") and file != "BaseTest.java":
                filepath = os.path.join(root, file)
                classname = file.replace('.java', '')
                
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()

                nl_comment = f"// {comments_dict.get(classname, 'Check the behavior.')}\n        " if is_t2 else ""
                replacement = nl_comment + placeholder

                new_content, count = re.subn(regex_pattern, replacement, content)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)

# 3. Create T3 (T2 + HTML Pages)
print("Creating Treatment 3 + Extracting HTMLs...")
recreate_dir(t3_dir)
# T3 uses exact same code as T2
t3_test_path = os.path.join(t3_dir, "src", "test", "java", "com", "example")
t2_test_path = os.path.join(t2_dir, "src", "test", "java", "com", "example")
if os.path.exists(t3_test_path): shutil.rmtree(t3_test_path)
shutil.copytree(t2_test_path, t3_test_path)

html_folder = os.path.join(t3_dir, "HTML_Pages")
os.makedirs(html_folder, exist_ok=True)

# Run a temporary project to dump HTML pages before assertions
recreate_dir(temp_html_runner)
temp_test_path = os.path.join(temp_html_runner, "src", "test", "java", "com", "example")
temp_dumps = os.path.join(temp_html_runner, "dumps")
os.makedirs(temp_dumps, exist_ok=True)

for root, _, files in os.walk(temp_test_path):
    for file in files:
        if file.endswith(".java") and file != "BaseTest.java":
            filepath = os.path.join(root, file)
            classname = file.replace('.java', '')
            
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Injecting java code to dump page source just before the very FIRST assertion
            dump_code = f'try {{ java.nio.file.Files.write(java.nio.file.Paths.get("dumps/{classname}.html"), driver.getPageSource().getBytes("UTF-8")); }} catch(Exception e) {{}}\n        \\1'
            capture_regex = r"((?:assertTrue|assertEquals|fail)\s*\([^;]+;)"
            new_content = re.sub(capture_regex, dump_code, content, count=1)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)

print(f"Running Maven on temporary project to extract HTMLs (This may take a minute) ...")
# Ignore error codes since injected code might cause compilation skips or test fails, but HTMLs will be generated
subprocess.run(["mvn", "clean", "test", "-DfailIfNoTests=false"], cwd=temp_html_runner, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Clean and Move HTMLs
dumped_files = os.listdir(temp_dumps)
print(f"Generated {len(dumped_files)} HTML files. Cleaning them from scripts and CSS...")

for dump_file in dumped_files:
    if dump_file.endswith(".html"):
        with open(os.path.join(temp_dumps, dump_file), 'r', encoding='utf-8', errors='ignore') as f:
            html_content = f.read()
            
        # Clean <script> and <style>
        html_content = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', '', html_content, flags=re.IGNORECASE)
        html_content = re.sub(r'<style\b[^<]*(?:(?!<\/style>)<[^<]*)*<\/style>', '', html_content, flags=re.IGNORECASE)
        
        with open(os.path.join(html_folder, dump_file), 'w', encoding='utf-8') as f:
            f.write(html_content)

if os.path.exists(temp_html_runner):
    shutil.rmtree(temp_html_runner)

print("All treatments successfully created!")
