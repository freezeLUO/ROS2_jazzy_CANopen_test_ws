from setuptools import find_packages, setup

package_name = 'canopen_bringup'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
        (
            'share/' + package_name + '/launch',
            ['launch/motor_pp.launch.py']
        ),
        (
            'share/' + package_name + '/config',
            ['config/bus.yml', 'config/README.txt', 'config/master.dcf']
        ),
        # 将 EDS 一并安装，便于在多工作目录中引用
        # EDS 文件
        (
            'share/' + package_name + '/config',
            ['config/ZeroErr_Driver_V1.5.eds']
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='freeze',
    maintainer_email='freeze@todo.todo',
    description='Bringup for ZeroErr motor via ros2_canopen (CiA402, Profile Position).',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'pp_set_target = canopen_bringup.pp_set_target:main',
        ],
    },
)
