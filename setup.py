# SPDX-FileCopyrightText: 2026 KEISHI YONEZAWA
# SPDX-License-Identifier: BSD-3-Clause

from setuptools import find_packages, setup

package_name = 'ad_revenue_estimator'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='KEISHI YONEZAWA',
    maintainer_email='Keishi1015@users.noreply.github.com',
    description='A ROS 2 package for estimating advertising revenue.',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'revenue_estimator = ad_revenue_estimator.revenue_estimator:main',
        ],
    },
)
