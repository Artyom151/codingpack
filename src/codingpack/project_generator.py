from .generators.base import ProjectGeneratorBase
from .generators.python.simple.generator import PythonSimpleMixin
from .generators.python.django.generator import PythonDjangoMixin
from .generators.python.flask.generator import PythonFlaskMixin
from .generators.python.fastapi.generator import PythonFastapiMixin
from .generators.python.aiohttp.generator import PythonAiohttpMixin
from .generators.python.pyramid.generator import PythonPyramidMixin
from .generators.python.tornado.generator import PythonTornadoMixin
from .generators.js.node.generator import JavaScriptNodeMixin
from .generators.js.express.generator import JavaScriptExpressMixin
from .generators.js.react.generator import JavaScriptReactMixin
from .generators.js.vue.generator import JavaScriptVueMixin
from .generators.js.angular.generator import JavaScriptAngularMixin
from .generators.js.nextjs.generator import JavaScriptNextjsMixin
from .generators.js.nuxt.generator import JavaScriptNuxtMixin
from .generators.js.svelte.generator import JavaScriptSvelteMixin
from .generators.ts.node.generator import TypeScriptNodeMixin
from .generators.ts.react.generator import TypeScriptReactMixin
from .generators.ts.angular.generator import TypeScriptAngularMixin
from .generators.ts.nestjs.generator import TypeScriptNestjsMixin
from .generators.go.simple.generator import GoSimpleMixin
from .generators.go.gin.generator import GoGinMixin
from .generators.go.echo.generator import GoEchoMixin
from .generators.rust.axum.generator import RustAxumMixin
from .generators.rust.actix.generator import RustActixMixin
from .generators.java.spring.generator import JavaSpringMixin
from .generators.java.micronaut.generator import JavaMicronautMixin
from .generators.kotlin.spring.generator import KotlinSpringMixin
from .generators.csharp.aspnet.generator import CsharpAspnetMixin
from .generators.php.laravel.generator import PhpLaravelMixin
from .generators.php.symfony.generator import PhpSymfonyMixin
from .generators.ruby.rails.generator import RubyRailsMixin
from .generators.ruby.sinatra.generator import RubySinatraMixin
from .generators.swift.vapor.generator import SwiftVaporMixin
from .generators.cpp.restbed.generator import CppRestbedMixin
from .generators.csharp.console.generator import CsharpConsoleMixin
from .generators.zig.http.generator import ZigHttpMixin
from .generators.dart.flutter.generator import DartFlutterMixin
from .generators.scala.play.generator import ScalaPlayMixin


class ProjectGenerator(
    PythonSimpleMixin,
    PythonDjangoMixin,
    PythonFlaskMixin,
    PythonFastapiMixin,
    PythonAiohttpMixin,
    PythonPyramidMixin,
    PythonTornadoMixin,
    JavaScriptNodeMixin,
    JavaScriptExpressMixin,
    JavaScriptReactMixin,
    JavaScriptVueMixin,
    JavaScriptAngularMixin,
    JavaScriptNextjsMixin,
    JavaScriptNuxtMixin,
    JavaScriptSvelteMixin,
    TypeScriptNodeMixin,
    TypeScriptReactMixin,
    TypeScriptAngularMixin,
    TypeScriptNestjsMixin,
    GoSimpleMixin,
    GoGinMixin,
    GoEchoMixin,
    RustAxumMixin,
    RustActixMixin,
    JavaSpringMixin,
    JavaMicronautMixin,
    KotlinSpringMixin,
    CsharpAspnetMixin,
    PhpLaravelMixin,
    PhpSymfonyMixin,
    RubyRailsMixin,
    RubySinatraMixin,
    SwiftVaporMixin,
    CppRestbedMixin,
    CsharpConsoleMixin,
    ZigHttpMixin,
    DartFlutterMixin,
    ScalaPlayMixin,
    ProjectGeneratorBase,
):
    pass
