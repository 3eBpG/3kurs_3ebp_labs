using UnityEngine;

public class Rotate_Column : MonoBehaviour
{
    public float rotateSpeed = 25f;
    public float left_lim = -160f;
    public float right_lim = 160f;

    void FixedUpdate()
    {
        Debug.Log("Вращение колонны: " + transform.localRotation.eulerAngles);

        if (Input.GetKey(KeyCode.Alpha1))
        {
            transform.Rotate(Vector3.down * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.y <= (360f + left_lim) && angles.y > right_lim + 1f)
            {
                _localRotation.eulerAngles = new Vector3(angles.x, 360f + left_lim, angles.z);
                transform.localRotation = _localRotation;
            }
        }

        if (Input.GetKey(KeyCode.Alpha2))
        {
            transform.Rotate(Vector3.up * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.y >= right_lim && angles.y < (360f + left_lim) - 1f)
            {
                _localRotation.eulerAngles = new Vector3(angles.x, right_lim, angles.z);
                transform.localRotation = _localRotation;
            }
        }
    }
}