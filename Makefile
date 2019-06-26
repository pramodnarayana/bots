# Makefile for Bots open source edi translator
#
# python command need to be in environ PATH

PYTHON = python

SETUP_FILE = setup.py

bdist_wheel_args =
# bdist_wheel_args = --build-number=
bdist_rpm_args = --source-only --requires="python>=2.7, django>=1.10.0, cherrypy>=3.1.0"
bdist_wininst_args = --no-target-compile --no-target-optimize --user-access-control=force --bitmap=botslogo.bmp --title="Bots open source edi translator"
# bdist_wininst_args += --install-script=postinstallation.py


.PHONY: sdist bdist_wheel bdist_rpm bdist_wininst test pytest clean clean_dist release_test release
all: sdist

sdist test pytest:
	@($(PYTHON) $(SETUP_FILE) $@)

bdist_wheel bdist_rpm bdist_wininst:
	@($(PYTHON) $(SETUP_FILE) $@ $($@_args))

clean:
	@($(PYTHON) $(SETUP_FILE) clean --all)

clean_dist:
	rm -rf dist/

release_test: clean_dist sdist
	@($(PYTHON) -m twine upload --verbose --repository-url https://test.pypi.org/legacy/ dist/*.tar.gz)

release: clean_dist sdist
	@($(PYTHON) -m twine upload --verbose dist/*.tar.gz)
