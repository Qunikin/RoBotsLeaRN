import os
from glob import glob

from setuptools import find_packages, setup

package_name = "ros2_talk"

setup(
    name=package_name,
    version="0.0.1",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Embodied AI Learner",
    maintainer_email="learner@example.com",
    description="Minimal ROS 2 talker/listener demo",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "talker = ros2_talk.talker:main",
            "listener = ros2_talk.listener:main",
        ],
    },
)
