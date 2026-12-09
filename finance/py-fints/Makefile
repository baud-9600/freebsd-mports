PORTNAME=	fints
DISTVERSION=	5.0.1
CATEGORIES=	finance python
MASTER_SITES=	https://files.pythonhosted.org/packages/aa/d5/4ca6bbf0f7faa2cfead2008db3b95e1b5ac0459b22c519a20c1d623dda1d/
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}
DISTNAME=	fints-${DISTVERSION}-py3-none-any
DISTFILES=	${DISTNAME}.whl
EXTRACT_SUFX=	.whl

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Pure-python FinTS 3.0 (HBCI) implementation
WWW=		https://github.com/raphaelm/python-fints

LICENSE=	LGPL3

# The wheel is used because the sdist needs setuptools>=77 (license-files),
# which the tree does not have yet. Installing the wheel avoids the backend.
USES=		python
USE_PYTHON=	flavors
NO_EXTRACT=	yes
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}bleach>0:www/py-bleach@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}mt940>0:finance/py-mt940@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}requests>0:www/py-requests@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}sepaxml>=2.7<3:finance/py-sepaxml@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}enum-tools>=0.12<0.13:devel/py-enum-tools@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}lxml>=6.0.2<7:devel/py-lxml@${PY_FLAVOR}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${STAGEDIR}${PYTHON_SITELIBDIR} && \
		${PYTHON_CMD} -m zipfile -e ${DISTDIR}/${DISTNAME}${EXTRACT_SUFX} .

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
