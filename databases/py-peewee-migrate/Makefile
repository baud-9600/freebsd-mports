PORTNAME=	peewee-migrate
DISTVERSION=	1.14.0
CATEGORIES=	databases python
MASTER_SITES=	https://files.pythonhosted.org/packages/3a/c2/11275a7d182e9c4547c294404ecff7fa45ad7ff4cfb6cc9fa6a2ef5c4756/
DISTNAME=	peewee_migrate-${DISTVERSION}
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

CHECKSUM=	sha256 7593d1bd5de93edd7378b534ae6d288712362df01735865f16b6e5656e1eb927

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/peewee_migrate && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/peewee_migrate

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
