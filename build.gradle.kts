plugins { id("com.android.application") version "8.7.3" }

android {
    namespace = "com.hskhalsa.flightdelay"
    compileSdk = 35
    defaultConfig { minSdk = 24; targetSdk = 35; versionCode = 36; versionName = "2.34" }
    sourceSets["main"].apply {
        manifest.srcFile("AndroidManifest.xml")
        java.setSrcDirs(listOf("build/stage/java"))
        assets.setSrcDirs(listOf("build/stage/assets"))
        res.setSrcDirs(emptyList<String>())
    }
}

// Flat repo: copy the two source files where Android expects them.
val stage = tasks.register<Copy>("stage") {
    into(layout.buildDirectory.dir("stage"))
    from("app.html") { into("assets") }
    from("MainActivity.java") { into("java") }
}
tasks.named("preBuild") { dependsOn(stage) }
