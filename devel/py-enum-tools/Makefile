PORTNAME=	enum-tools
DISTVERSION=	0.12.0
CATEGORIES=	devel python
MASTER_SITES=	https://files.pythonhosted.org/packages/75/fc/cc600677fe58519352ae5fe9367d05d0054faa47e8c57ef50a1bb9c77b0e/
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}
DISTNAME=	enum_tools-${DISTVERSION}-py3-none-any
DISTFILES=	${DISTNAME}.whl
EXTRACT_SUFX=	.whl

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Tools to expand Python's enum module
WWW=		https://github.com/domdfcoding/enum-tools

LICENSE=	LGPL3

# The sdist builds with the whey backend, which is not in the tree.
USES=		python
USE_PYTHON=	flavors
NO_EXTRACT=	yes
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}pygments>=2.6.1:textproc/py-pygments@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}typing-extensions>=3.7.4.3:devel/py-typing-extensions@${PY_FLAVOR}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${STAGEDIR}${PYTHON_SITELIBDIR} && \
		${PYTHON_CMD} -m zipfile -e ${DISTDIR}/${DISTNAME}${EXTRACT_SUFX} .

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
