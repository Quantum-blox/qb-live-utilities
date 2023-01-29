pip3 uninstall -y vqt_utils

rm -r dist

python3 -m build

pip3 install dist/*.whl