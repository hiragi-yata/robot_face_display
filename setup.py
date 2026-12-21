from setuptools import find_packages, setup

package_name = 'robot_face_display'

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
    maintainer='Shuya Yata',
    maintainer_email='shuyata1218maple@gmail.com',
    description='A ROS 2 package that shows a robot face in the terminal. Its expression changes with the battery level, obstacle distance and velocity commands.',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'face = robot_face_display.face:main'
        ],
    },
)
