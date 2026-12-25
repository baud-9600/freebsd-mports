PORTNAME=	peewee-migrate
DISTVERSION=	1.14.0
CATEGORIES=	databases python
MASTER_SITES=	PYPI
DISTNAME=	peewee-migrate-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Simple database migrations for peewee
WWW=		https://github.com/klen/peewee_migrate

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}click>0:devel/py-click@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}peewee>=3,<4:databases/py-peewee@${PY_FLAVOR}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/peewee_migrate && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/peewee_migrate

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
