PORTNAME=	norfair
DISTVERSION=	2.3.0
CATEGORIES=	devel python
MASTER_SITES=	https://files.pythonhosted.org/packages/24/ce/b8d1562feb7f1db662e8ed8e25831983f857a57bed8795a47cbe8ceb38e3/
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

CHECKSUM=	sha256 8331c7fb2290fe92e9cd73877d43b0a5134fafd8846082002a9b545845d2a79c

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/norfair && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/norfair

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
