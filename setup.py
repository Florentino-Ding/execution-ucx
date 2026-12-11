"""Setuptools build hook for the Bazel-built extension and UCX libraries."""

import os
import platform
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext
from setuptools.errors import PlatformError

ROOT = Path(__file__).resolve().parent


class BazelBuildExt(build_ext):
    def run(self):
        if (
            sys.implementation.name != "cpython"
            or sys.version_info[:2] not in {(3, 12), (3, 14)}
            or sysconfig.get_config_var("Py_GIL_DISABLED")
            or sys.abiflags
            or platform.system() != "Linux"
            or platform.machine() != "x86_64"
        ):
            raise PlatformError(
                "Axon requires standard CPython 3.12 or 3.14 on x86-64 Linux."
            )

        config = [f"--config=python{sys.version_info.major}{sys.version_info.minor}"]
        if os.environ.get("AXON_PORTABLE_WHEEL") == "1":
            config.append("--config=python_wheel")
        subprocess.run(
            [
                "bazel",
                "build",
                *config,
                "//axon/python:axon/_axon.so",
                "//axon/python:copy_ucx_core_libs",
                "//axon/python:copy_ucx_transport_libs",
            ],
            cwd=ROOT,
            check=True,
        )
        bazel_bin = subprocess.check_output(
            ["bazel", "info", *config, "bazel-bin"], cwd=ROOT, text=True
        ).strip()
        native = Path(bazel_bin) / "axon/python/axon"
        extension = Path(self.get_ext_fullpath("axon._axon"))
        extension.parent.mkdir(parents=True, exist_ok=True)
        self.stage_file(native / "_axon.so", extension)

        # UCX discovers transport plugins relative to libucs, in libs/ucx.
        libs = extension.parent / "libs"
        for src, dst in [
            (native / "libs", libs),
            (native / "ucx_modules", libs / "ucx"),
        ]:
            # Older editable installs may point this directory into Bazel's output tree.
            if dst.is_symlink():
                dst.unlink()
            dst.mkdir(exist_ok=True)
            for old in dst.glob("*.so*"):
                if not (src / old.name).is_file():
                    old.unlink()
            for library in src.iterdir():
                self.stage_file(library, dst / library.name)

    def stage_file(self, src, dst):
        if self.inplace or dst.is_symlink():
            dst.unlink(missing_ok=True)
        if self.inplace:
            dst.symlink_to(src)
        else:
            shutil.copyfile(src, dst)


# Also support the existing pip install -e ./axon/python entry point.
os.chdir(ROOT)
setup(
    ext_modules=[Extension("axon._axon", sources=[])],
    cmdclass={"build_ext": BazelBuildExt},
)
