PORTNAME=	actualpy
DISTVERSION=	0.23.0
CATEGORIES=	finance python
MASTER_SITES=	https://files.pythonhosted.org/packages/c5/ea/76d701f5b5ac1dbe718f659804ec5e25874c5b1b5311ccb1f08b3213bc07/
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}
DISTNAME=	actualpy-${DISTVERSION}-py3-none-any
DISTFILES=	${DISTNAME}.whl
EXTRACT_SUFX=	.whl

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Python API for the Actual Budget sync server
WWW=		https://github.com/bvanelli/actualpy

LICENSE=	MIT

# The sdist needs setuptools>=77 (license-files); the tree still ships 63.
USES=		python
USE_PYTHON=	flavors
NO_EXTRACT=	yes
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}httpx>=0.27:www/py-httpx@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}sqlmodel>=0.0.18:databases/py-sqlmodel@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pydantic2>=2<3:devel/py-pydantic2@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}sqlalchemy20>=2:databases/py-sqlalchemy20@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}proto-plus>=1:devel/py-proto-plus@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}protobuf>=4:devel/py-protobuf@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}cryptography>=42:security/py-cryptography@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}python-dateutil>=2.9.0:devel/py-python-dateutil@${PY_FLAVOR}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${STAGEDIR}${PYTHON_SITELIBDIR} && \
		${PYTHON_CMD} -m zipfile -e ${DISTDIR}/${DISTNAME}${EXTRACT_SUFX} .

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
