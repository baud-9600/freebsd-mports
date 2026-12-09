PORTNAME=	mt940
DISTVERSION=	5.1.3
CATEGORIES=	finance python
MASTER_SITES=	PYPI
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}
DISTNAME=	mt_940-${DISTVERSION}-py3-none-any
DISTFILES=	${DISTNAME}.whl
EXTRACT_SUFX=	.whl

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Parser for MT940 bank statement files
WWW=		https://github.com/wolph/mt940

LICENSE=	BSD3CLAUSE

# The sdist builds with uv_build, which is not in the tree. The wheel is pure
# python, so installing it directly avoids porting the build tool.
USES=		python
USE_PYTHON=	flavors
NO_EXTRACT=	yes
NO_BUILD=	yes
NO_ARCH=	yes

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${STAGEDIR}${PYTHON_SITELIBDIR} && \
		${PYTHON_CMD} -m zipfile -e ${DISTDIR}/${DISTNAME}${EXTRACT_SUFX} .

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
