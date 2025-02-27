pip3 uninstall -y qb_utilities

rm -r dist

python3 -m build

mkdir -p dist_packages

rm dist_packages/qb_utilities*.whl

cp dist/*.whl dist_packages/

pip3 install dist/*.whl
