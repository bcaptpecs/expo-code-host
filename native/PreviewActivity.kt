package com.expocode.host

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import com.facebook.react.ReactApplication
import com.facebook.react.ReactDelegate
import com.facebook.react.modules.core.DefaultHardwareBackBtnHandler

/**
 * PoC: the React Native preview surface inside the Expo host. It reuses the host's
 * Expo-configured ReactHost. Expo modules require the foreground Activity to be an
 * AppCompatActivity, hence the AppCompat base class and `@style/AppTheme`.
 */
class PreviewActivity : AppCompatActivity(), DefaultHardwareBackBtnHandler {
    private var delegate: ReactDelegate? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val host = (application as? ReactApplication)?.reactHost
        if (host == null) {
            finish()
            return
        }

        val d = ReactDelegate(this, host, "main", null)
        delegate = d
        d.loadApp()

        val root = d.reactRootView
        if (root != null) {
            setContentView(root)
        } else {
            finish()
        }
    }

    override fun onResume() {
        super.onResume()
        delegate?.onHostResume()
    }

    override fun onPause() {
        super.onPause()
        delegate?.onHostPause()
    }

    override fun onDestroy() {
        try {
            delegate?.onHostDestroy()
        } catch (_: Throwable) {
            // ignore: the host may already be torn down
        }
        delegate = null
        super.onDestroy()
    }

    override fun invokeDefaultOnBackPressed() {
        finish()
    }
}
