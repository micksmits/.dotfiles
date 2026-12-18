# Define Zim location
: ${ZIM_HOME=${ZDOTDIR:-${HOME}}/.zim}
if [[ -r "$HOME/.cargo/env" ]]; then
  . "$HOME/.cargo/env"
fi

# Supabase CLI: pass the login token via SUPABASE_ACCESS_TOKEN so the CLI
# doesn't read the keychain itself. Its binary changes with every version, so
# "Always Allow" never sticks for it; macOS's `security` tool keeps one identity.
supabase() {
  if [[ -z $SUPABASE_ACCESS_TOKEN ]]; then
    local token
    token=$(security find-generic-password -s "Supabase CLI" -a access-token -w 2>/dev/null)
    token=${token#go-keyring-base64:}
    [[ -n $token ]] && token=$(printf %s "$token" | base64 -d 2>/dev/null)
    if [[ $token == sbp_* ]]; then
      SUPABASE_ACCESS_TOKEN=$token command supabase "$@"
      return
    fi
  fi
  command supabase "$@"
}
