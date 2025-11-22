#!/usr/bin/env bash
set -euo pipefail

# Validate project name
if [[ -z "${1-}" ]]; then
    echo "[ERROR] No project name provided. Usage: $0 <project_name>"
    exit 1
fi


PROJECT_NAME=${1:-my_project}
ORCHESTRATOR_NAME="${PROJECT_NAME}_orchestrator"

# Check if project folder exists
if [[ -d "$PROJECT_NAME" ]]; then
    echo "[ERROR] Folder '$PROJECT_NAME' already exists. Choose a different project name."
    exit 1
fi

# Check if mix is installed
if ! command -v mix &>/dev/null; then
    echo "[ERROR] Elixir 'mix' command not found. Please install Elixir first."
    exit 1
fi

echo "[INFO] Bootstrapping project '$PROJECT_NAME'..."

# 1. Create base folders
mkdir -p "$PROJECT_NAME"/{scripts,apps,orchestrator,logs,data}
sleep 0.45
mkdir -p "$PROJECT_NAME/scripts"/{bash,c,python,julia,go,cpp,elixir}
sleep 0.45

# 2. Generate dummy Bash nodes
declare -a bash_scripts=("check-installed.sh" "verify-repo.sh" "install-package.sh" "track-files.sh")

for script in "${bash_scripts[@]}"; do
  path="$PROJECT_NAME/scripts/bash/$script"
  if [[ ! -f "$path" ]]; then
    cat <<EOL >"$path"
#!/usr/bin/env bash
# Dummy script: $script
PACKAGE="\$1"
echo "[DUMMY] $script called for package: \$PACKAGE"
exit 0
EOL
    chmod +x "$path"
    echo "[INFO] Created dummy node: $script"
  fi
done

# 3. Generate scripts.yml manifest for orchestrator
MANIFEST="$PROJECT_NAME/orchestrator/scripts.yml"
cat <<EOL >"$MANIFEST"
scripts:
  - name: check_installed
    path: ../scripts/bash/check-installed.sh
    language: bash
    args: ["{{package}}"]
    depends_on: []

  - name: verify_repo
    path: ../scripts/bash/verify-repo.sh
    language: bash
    args: ["{{package}}"]
    depends_on:
      - check_installed

  - name: install_package
    path: ../scripts/bash/install-package.sh
    language: bash
    args: ["{{package}}"]
    depends_on:
      - verify_repo

  - name: track_files
    path: ../scripts/bash/track-files.sh
    language: bash
    args: ["{{package}}"]
    depends_on:
      - install_package
EOL
echo "[INFO] Created manifest: $MANIFEST"

# 4. Generate Elixir Mix orchestrator
cd "$PROJECT_NAME/orchestrator"
mix new "$ORCHESTRATOR_NAME" --sup
cd -

echo "[INFO] Project '$PROJECT_NAME' bootstrap completed."
echo "[INFO] Next steps:"
echo " 1. Open $PROJECT_NAME/orchestrator/$ORCHESTRATOR_NAME"
echo " 2. Add code to orchestrator/lib/$ORCHESTRATOR_NAME/orchestrator.ex to load scripts.yml and call dummy nodes"
echo " 3. Test orchestrator with dummy nodes first"
