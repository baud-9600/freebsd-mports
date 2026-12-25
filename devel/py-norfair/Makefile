PORTNAME=	norfair
DISTVERSION=	2.3.0
CATEGORIES=	devel python
MASTER_SITES=	PYPI
DISTNAME=	norfair-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Fair and simple object tracking
WWW=		https://github.com/tryolabs/norfair

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}filterpy>=1.4.5,<2:devel/py-filterpy@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}numpy>0:math/py-numpy@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}rich>0:textproc/py-rich@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}scipy>0:science/py-scipy@${PY_FLAVOR}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/norfair && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/norfair

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
