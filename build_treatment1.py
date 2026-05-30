import os
import shutil
import re

source_dir = r"C:\Users\mhmah\OneDrive\Desktop\University\FSTT\Final_Assignments\Functional_Assignment\maven_selenium_project_Petclinic"
dest_dir = r"C:\Users\mhmah\OneDrive\Desktop\University\FSTT\Final_Assignments\Functional_Assignment\Petclinic_Treatment1_NoComment"

# کامنت جایگزین طبق داکیومنت استاد
placeholder = "// Insert here a JUnit 5 assertion\n        // that correctly reflects the purpose of the test."

def ignore_files(dir, files):
    # فولدرهای سنگین یا گیت و بی‌استفاده رو کپی نمی‌کنیم تا سریع‌تر تموم بشه
    return [f for f in files if f in ('target', '.git', '.vscode', '.idea', 'maven-status')]

print(f"Copying project to {dest_dir} ...")
if os.path.exists(dest_dir):
    shutil.rmtree(dest_dir)

shutil.copytree(source_dir, dest_dir, ignore=ignore_files)

test_dir = os.path.join(dest_dir, "src", "test", "java", "com", "example")

# این Regex کدهای assertTrue و assertEquals رو به همراه پرانتزها و آرگومان‌هاشون پیدا میکنه
# فرض بر اینه که داخل پارامترهای این متدها، سیمی‌کالن (;) استفاده نشده.
regex_pattern = r"(assertTrue|assertEquals)\s*\([^;]+;"

for root, _, files in os.walk(test_dir):
    for file in files:
        if file.endswith(".java") and file != "BaseTest.java":
            filepath = os.path.join(root, file)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            new_content, count = re.subn(regex_pattern, placeholder, content)
            
            if count > 0:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print(f"[{file}] -> Replaced {count} assertion(s)")
            else:
                print(f"[{file}] -> No assertions found.")

print("\nDone! Treatment 1 folder is ready.")
