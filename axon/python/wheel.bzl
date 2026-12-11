"""Stage UCX shared libraries and their notices for the Python package."""

def _copy_to_dir_impl(ctx):
    out_dir = ctx.actions.declare_directory(ctx.attr.dirname)
    files = {src: src.basename for src in ctx.files.srcs}
    for target, name in ctx.attr.notices.items():
        files[target.files.to_list()[0]] = name

    args = ctx.actions.args()
    args.add(out_dir.path)
    args.add(ctx.attr.rpath)
    for src, name in files.items():
        args.add(src.path)
        args.add(name)

    ctx.actions.run_shell(
        inputs = files.keys(),
        outputs = [out_dir],
        arguments = [args],
        command = """
            set -eu
            out_dir="$1"
            rpath="$2"
            shift 2
            mkdir -p "$out_dir"
            while (( $# )); do
                src="$1"
                name="$2"
                shift 2
                if [[ "$name" == *.so* ]]; then
                    # Ship only the runtime SONAME, skipping linker aliases.
                    soname=$(patchelf --print-soname "$src")
                    [[ -z "$soname" || "$name" == "$soname" ]] || continue
                    cp -L "$src" "$out_dir/$name"
                    chmod u+w "$out_dir/$name"
                    patchelf --set-rpath "$rpath" "$out_dir/$name"
                else
                    cp "$src" "$out_dir/$name"
                fi
            done
        """,
        mnemonic = "CopyAndPatchFiles",
        use_default_shell_env = True,
    )

    return [DefaultInfo(files = depset([out_dir]), runfiles = ctx.runfiles(files = [out_dir]))]

copy_to_dir = rule(
    implementation = _copy_to_dir_impl,
    attrs = {
        "srcs": attr.label_list(allow_files = True),
        "dirname": attr.string(mandatory = True),
        "notices": attr.label_keyed_string_dict(allow_files = True),
        "rpath": attr.string(mandatory = True),
    },
)
