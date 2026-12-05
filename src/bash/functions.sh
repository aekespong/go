# Loaded by the root launcher; retain the absolute path for later calls.
_GO_RUNNER="$_go_root/src/python/run.py"

go() {
    local path_file status destination
    path_file=$(mktemp) || return 1
    GO_PATH_FILE="$path_file" python3 "$_GO_RUNNER" "$@"
    status=$?
    destination=$(cat -- "$path_file")
    rm -f -- "$path_file"
    if [[ $status -eq 0 && -n $destination ]]; then
        builtin cd -- "$destination" && pwd
        return $?
    fi
    return "$status"
}

gogrep() {
    if [[ $# -eq 0 ]]; then
        python3 "$_GO_RUNNER" --bare
    else
        python3 "$_GO_RUNNER" --bare | grep "$@"
    fi
}
alias gog='gogrep'
