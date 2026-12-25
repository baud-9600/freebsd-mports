PORTNAME=	onvif-zeep
DISTVERSION=	4.0.2
CATEGORIES=	net python
MASTER_SITES=	https://files.pythonhosted.org/packages/d9/52/1c420b3c6d654f0f7e47c614fa9aa3b07fec90e17e47c49345e6d57742b5/
DISTNAME=	onvif_zeep_async-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Async ONVIF client based on zeep
WWW=		https://github.com/hunterjm/python-onvif-zeep-async

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}aiohttp>0:www/py-aiohttp@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}ciso8601>0:devel/py-ciso8601@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}httpx>0:www/py-httpx@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}yarl>0:www/py-yarl@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}zeep>0:net/py-zeep@${PY_FLAVOR}

CHECKSUM=	sha256 39b732d30579e9dcf7e2c5f624229652a2f18a22a6c2cc296ee56368a4d72d53

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/onvif && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/onvif

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
